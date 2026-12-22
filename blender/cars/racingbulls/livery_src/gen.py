"""Draws the VCARB 03 livery (Las Vegas 2026) as flat SVG art in ../livery. Run: uv run --with fonttools python gen.py
Positions are design-frame mm read from calibrated photos (see research/cars/racingbulls/dossier.md)."""
import json
from lib import *
W, NAVY, YEL, RED, BLK, CARB = '#f4f5f8', '#11155f', '#ffbd14', '#e5261c', '#101114', '#131418'
RBT, HUG, NUM, GRN, FORD, TUD = '#dd1f35', '#ee3d42', '#e6301f', '#00d860', '#1c3fa8', '#dc2027'
z = lambda pts: [(p[0], -p[1], *p[2:]) for p in pts]                        # (x, z up) -> svg

# ------------------------------------------------------------------ colour shapes, seen from the left, x rearward, z up
NOSE_LOW = [(-1300, 236, 1), (-1192, 236, 1), (-1112, 273), (-1060, 265), (-1000, 262), (-900, 288), (-800, 318), (-710, 346), (-640, 368, 1)]
CH_LOW = [(-470, 497, 1), (-400, 524), (-300, 553), (-150, 592), (0, 613), (150, 630), (300, 648), (368, 651), (410, 630), (450, 600), (520, 546), (596, 487, 1), (760, 485, 1), (1030, 487, 1), (880, 622, 1), (960, 640, 1)]
STRIPE = [(-440, 511, 1), (-400, 524), (-300, 553), (-150, 592), (0, 613), (150, 630), (300, 648), (368, 651), (410, 630), (450, 600), (520, 546), (596, 487, 1), (560, 487, 1), (515, 523), (470, 565), (420, 590), (330, 603), (150, 600), (0, 590), (-100, 572), (-250, 541), (-350, 520), (-420, 505, 1)]
SHOULDER = [(1000, 660, 1), (1120, 640), (1200, 632), (1240, 618), (1278, 598), (1316, 556), (1380, 494), (1475, 420), (1554, 339), (1617, 283), (1681, 248, 1)]
LEAF_LOW = [(1681, 248, 1), (1781, 213), (1935, 177), (2091, 156), (2251, 148), (2417, 158), (2520, 178), (2596, 200, 1)]
LEAF_TOP = [(2596, 200, 1), (2562, 235), (2519, 280), (2471, 318), (2419, 348), (2319, 383), (2167, 433), (2027, 478), (1864, 520, 1)]
COVER_LOW = [(1864, 520, 1), (2000, 519), (2130, 521), (2250, 530), (2380, 552), (2500, 580), (2620, 607), (2750, 636), (2850, 655), (2920, 675), (2962, 704, 1)]
FIN_EDGE = [(2962, 704, 1), (2880, 748), (2800, 785), (2740, 808), (2690, 838, 1)]


def sideshapes():
    o = [rect(-1400, -1300, 5900, 1400, CARB)]
    white = CH_LOW + [(1000, 660, 1)] + SHOULDER[1:] + LEAF_LOW[1:] + LEAF_TOP[1:] + COVER_LOW[1:] + FIN_EDGE[1:] + [(2400, 1000, 1), (2400, 1300, 1), (-640, 1300, 1), (-640, 497, 1)]
    o += [poly(z([(-470, 1300), (-470, 497), *[(p[0], p[1]) for p in CH_LOW], (1000, 1300)]), W), shape(z(white), W)]
    o += [shape(z(STRIPE), NAVY)]
    o += [shape(z(SHOULDER + [(1600, 284), (1500, 342), (1400, 420), (1330, 474), (1260, 516), (1150, 546), (1000, 556, 1)]), NAVY)]
    o += [shape(z(LEAF_TOP[::-1] + [(2655, 184), (2735, 204), (2784, 227, 1), (2745, 272), (2690, 318), (2600, 375), (2500, 410), (2300, 455), (2100, 490), (1980, 508)]), NAVY)]
    o += [shape(z(COVER_LOW + [(3050, 692), (3150, 667), (3250, 622), (3370, 566, 1), (3370, 548, 1), (3250, 580), (3140, 613), (3050, 611), (2900, 580), (2750, 562), (2650, 548), (2500, 536), (2300, 526), (2100, 518), (1980, 516)]), NAVY)]
    # yellow engine cover and headrest, black/navy fairing behind the halo foot
    ylow = [(1500, 850, 1), (1640, 815), (1750, 763), (1850, 737), (1930, 724), (1990, 709), (2060, 689), (2130, 678), (2195, 690), (2262, 728, 1), (2300, 800, 1), (2330, 1300, 1), (1500, 1300, 1)]
    o += [shape(z(ylow), YEL)]
    # fin and the wedge behind the bull's back
    o += [shape(z(FIN_EDGE + [(2690, 1300, 1), (3500, 1300, 1), (3500, 704, 1)]), BLK), poly(z([(2400, 1300), (2400, 1012), (2560, 945), (2700, 868), (2700, 1300)]), BLK)]
    # nose
    o += [shape(z(NOSE_LOW + [(-640, 368, 1), (-520, 380, 1), (-470, 430, 1), (-560, 1300, 1), (-1300, 1300, 1)]), YEL)]
    o += [shape(z([(-642, 1300, 1), (-642, 505, 1), (-618, 488), (-560, 474), (-508, 466), (-470, 480, 1), (-450, 512, 1), (-440, 1300, 1)]), W)]
    o += [mark('noseL_all', YEL), mark('noseL_red', RED)]
    # bull on the engine cover; its snout is hidden by the duct in the photo and is completed from the right side
    o += [mark('bullL_all', YEL), shape(z([(2095, 1000), (2050, 912), (2010, 858), (1952, 804, 1), (1984, 806), (1986, 790, 1), (2012, 806), (2040, 826), (2090, 830, 1)]), RED), mark('bullL_red', RED)]
    return o


def fia(cx, cy, w, col): return f'<g transform="translate({cx} {cy}) scale({w/141}) translate(236 487)">' + mark('fia', col) + '</g>'


def side(R):
    s = -1 if R else 1; X = lambda x: s*x; o = [g(sideshapes(), 'scale(-1 1)' if R else '')]
    c = lambda a, b: X((a+b)/2)
    if R: o += [warp(VISA, (0, 8.24, 24, 15.76), [(-2348, -318), (-1692, -509), (-1634, -308), (-2370, -145)], NAVY)]
    else: o += [warp(VISA, (0, 8.24, 24, 15.76), [(1560, -482), (2268, -302), (2228, -158), (1556, -329)], NAVY)]
    o += [mark('redbullL', RBT, 'translate(-4925 -5)' if R else '', f' stroke="{RBT}" stroke-width="3.5"')]
    o += [g([cash(X(1848), -658, 88, GRN, W), text('Cash App', 'helvm', 41, c(1507, 1787), -638, '#0c0d10', w=280)]) if R else g([cash(1546, -646, 88, GRN, W), text('Cash App', 'helvm', 42, 1751, -624, '#0c0d10', w=272)])]
    o += [circ(X(1945), -750, 40, 'none', ' stroke="#e2650f" stroke-width="4.5"'), text('E', 'helv', 46, X(1945), -727, '#e2650f')]
    o += [ford(X(2690), -487, 290, FORD, W), text('RACING', 'black', 29, X(2712), -389, W, w=304)]
    o += [text('HUGO', 'anh', 72, c(538, 868), -531, HUG, w=330), mobil(c(730, 984), -441, 268, W, W)]
    o += [fia(X(-236), -487, 141, W), circ(X(-142), -524, 8, 'none', ' stroke="#e6f22b" stroke-width="7"')]
    # race number on the fin
    if R: o += [poly([(-2912, -815), (-2815, -815), (-2815, -750), (-2912, -716)], BLK)]
    n = g([mark('num30L_red', W, '', f' stroke="{W}" stroke-width="38" stroke-linejoin="round"'), mark('num30L_red', NUM)], f'translate({X(3092 if R else 3060)} -790) rotate({-13 if R else 0}) translate(-3060 790)')
    o += [f'<g data-driver="30">{n}</g>', f'<g data-driver="41">{num41(X(3064), -790, 262, 146, NUM, W, 19, 20, -6.5 if R else 6.5)}</g>']
    # panel seams
    o += [f'<g fill="none" stroke="#9aa0ab" stroke-width="1.6" opacity=".75"><path d="M{X(1262)} -600 V-705 M{X(2050)} -655 H{X(2228)} M{X(2050)} -655 V-540"/></g>']
    return o


save('side_L', '-1300 -1200 5700 1200', side(False), 'Seen from the left: x = rearward, y = -z.')
save('side_R', '-4400 -1200 5700 1200', side(True), 'Seen from the right, nose to the right: x = -rearward, y = -z.')

THIRTY = 'M2 0 H36 Q46 0 46 14 V37 Q46 46 38 50 Q46 54 46 63 V86 Q46 100 36 100 H0 V80 H20 Q25 80 25 75 V65 Q25 60 20 60 H7 V41 H20 Q25 41 25 36 V26 Q25 21 20 21 H0Z M64 0 H88 Q100 0 100 14 V86 Q100 100 88 100 H64 Q52 100 52 86 V14 Q52 0 64 0Z M71 24 V76 H81 V24Z'
# ------------------------------------------------------------------ top (x rearward, y = car left, nose to the left)
both = lambda f: [g(f), g(f, 'scale(1 -1)')]                                # half shapes reach 4 mm past the centreline so no seam shows
BULL = lambda w, col, flip=1: f'<g transform="scale({flip*w/402} {w/402}) translate(616 437)">{mark("noseL_red", col)}</g>'   # small full bull, faces left, centred
o = [rect(-1400, -1100, 5900, 2200, CARB)]
chw = [(-660, -4, 1), (-660, 150, 1), (-560, 170, 1), (-440, 128, 1), (-280, 132), (-100, 138), (140, 146), (345, 155, 1), (450, 206, 1), (470, 330, 1), (960, 340, 1), (960, -4, 1)]
o += both([shape([(-440, 128, 1), (-280, 132), (-100, 138), (140, 146), (345, 155, 1), (450, 206, 1), (440, 330, 1), (-440, 330, 1)], NAVY)]) + both([shape(chw, W)])
o += both([shape([(960, -4, 1), (960, 330, 1), (1010, 385), (1108, 521), (1170, 588), (1284, 668), (1400, 760, 1), (1700, 800, 1), (2100, 760, 1), (2560, 520, 1), (2700, 330, 1), (2960, 90, 1), (2960, -4, 1)], W),
           shape([(960, 330, 1), (1010, 385), (1108, 521), (1170, 588), (1284, 668), (1400, 760, 1), (900, 800, 1), (900, 330, 1)], NAVY),
           shape([(1864, 437, 1), (2052, 413), (2187, 380), (2322, 319), (2456, 252), (2591, 190), (2760, 120), (2960, 40, 1), (3400, 30, 1), (3400, 560, 1), (2560, 520, 1), (2524, 460), (2254, 456), (2052, 447)], BLK),
           shape([(1864, 437, 1), (2052, 413), (2187, 380), (2322, 319), (2456, 252), (2591, 190), (2760, 120), (2960, 40, 1), (3370, 40, 1), (3370, 75, 1), (3000, 120), (2760, 190), (2591, 262), (2456, 315), (2322, 362), (2187, 402), (2052, 428)], NAVY),
           shape([(1864, 437, 1), (2052, 447), (2254, 456), (2524, 460, 1), (2640, 420, 1), (2500, 400), (2254, 425), (2052, 437)], NAVY),
           shape([(1500, -4, 1), (1500, 215, 1), (1640, 240), (1780, 262), (1918, 275), (2025, 262), (2130, 230), (2230, 180, 1), (2230, -4, 1)], YEL)])
o += both([shape([(2160, -4, 1), (2100, 80), (2035, 180), (2010, 260, 1), (2380, 240, 1), (2700, 110, 1), (2700, -4, 1)], RED), shape([(2700, -4, 1), (2700, 60, 1), (2962, 40, 1), (2962, -4, 1)], W), shape([(2962, -4, 1), (2962, 60, 1), (3400, 60, 1), (3400, -4, 1)], NAVY)])
# nose
o += [poly([(-1300, -200), (-660, -200), (-660, 200), (-1300, 200)], YEL)]
nose = [shape([(-870, 132, 1), (-848, 112), (-820, 88), (-770, 64), (-722, 38), (-698, 34), (-672, 44), (-610, 82), (-560, 118), (-470, 148, 1), (-440, 215, 1), (-870, 215, 1)], RED),
        shape([(-846, 104), (-832, 88), (-802, 84), (-776, 96), (-778, 104), (-808, 104), (-826, 116)], YEL), shape([(-744, 72), (-732, 60), (-722, 58), (-728, 76), (-742, 82)], YEL), line([(-700, 30), (-672, 38), (-608, 77), (-556, 114), (-470, 142)], YEL, 7), circ(-522, 128, 12, RED, f' stroke="{YEL}" stroke-width="8"')]
o += [shape([(-660, -26, 1), (-692, -28), (-697, 0), (-692, 28), (-660, 26, 1), (-600, 0, 1)], YEL), poly([(-698, 26), (-698, -26), (-640, -52), (-560, -112), (-430, -120), (-430, 120), (-560, 112), (-640, 52)], W), shape([(-660, -40, 1), (-694, -28, 1), (-698, 0), (-694, 28, 1), (-660, 40, 1)], W)] + both(nose)
o += [shape([(-1300, -200, 1), (-1040, -200, 1), (-1040, -116, 1), (-1100, -98), (-1140, -72), (-1168, -38), (-1178, 0), (-1168, 38), (-1140, 72), (-1100, 98), (-1040, 116, 1), (-1040, 200, 1), (-1300, 200, 1)], BLK), f'<g transform="translate(-1218 0) rotate(90) scale(.17) translate(-3892 735)">{mark("rbEP", W)}</g>']
R9 = 90; o += ['<g stroke="#17181c" stroke-width="1.1">']
o.insert(-1, ford(-1128, 0, 98, FORD, W, R9)); o += [text('RACING', 'black', 9, -1163, 0, '#c8321d', w=92, rot=R9), neft(-596, 0, 128, '#17181c', R9), introl(-524, 0, 160, '#17181c', R9), pirelli(-458, 0, 200, '#17181c', R9), octave(-400, 0, 226, '#17181c', R9), dyna(-347, 0, 226, '#17181c', R9), '</g>']
o += [cashapp(-280, -115, 27, '#17181c', W, '#17181c', R9, .6, 158), visa(-199, 0, 236, 66, '#17181c', R9), f'<g data-driver="30"><path transform="translate(-4 0) rotate(90) skewX(-10) scale(1.96 1.76) translate(-50 -50)" d="{THIRTY}" fill="{NAVY}" fill-rule="evenodd"/></g>', f'<g data-driver="41">{num41(-4, 0, 196, 176, NAVY, None, 0, -12, R9)}</g>']
o += [f'<g fill="none" stroke="#a9afba" stroke-width="1.8"><path d="M-110 -138V138M112 -146V146"/><path d="M200 -30H340A10 10 0 0 1 350 -20V20A10 10 0 0 1 340 30H200A10 10 0 0 1 190 20V-20A10 10 0 0 1 200 -30Z"/></g>', circ(270, 0, 19, '#0c0d10'), *[circ(a, b, 5, '#23252b') for a, b in ((178, -112), (178, 112), (352, -62), (352, 62), (735, -160), (735, 160), (840, -178), (840, 178))]]
o += [text('TUDOR', 'clar', 33, 381-16, 0, '#17181c', w=206, rot=R9, ls=5), tudor_shield(445, 0, 54, TUD, R9), cashapp(530, -120, 27, GRN, W, '#17181c', R9, .6, 158), visa(608, 0, 236, 72, NAVY, R9)]
o += [circ(738, 0, 58, YEL), f'<g transform="translate(738 74) rotate(90)">{BULL(108, RBT)}</g>', f'<g transform="translate(738 -74) rotate(90)">{BULL(108, RBT, -1)}</g>']
o += [text('Red', 'futb', 50, 836, -88, RBT, w=112, rot=R9), text('Bull', 'futb', 50, 836, 78, RBT, w=128, rot=R9)]
o += [f'<g data-driver="30">{circ(722, 104, 21, "#f3d21c")}{shape([(706, 92), (722, 84), (738, 92), (728, 104), (712, 102)], "#c21f6b")}{circ(722, 106, 6, "#1a2a6c")}{text("N", "helv", 10, 700, 86, "#c8321d", rot=R9)}</g>']
# cockpit surround, sidepod deck and headrest marks. Left reads towards the nose, right towards the tail, as the driver's camera shows
for s in (1, -1):
    r = 180 if s > 0 else 0; o += [g([text('TUDOR', 'clar', 31, 0, 0, '#17181c', w=158, ls=3), tudor_shield(-104, -15, 40, TUD), tudor_shield(104, -15, 40, TUD), xm(0, 34, 150, '#17181c')], f'translate(1138 {s*252}) rotate({r})')]
    o += [text('Nouryon', 'av', 25, 1162, s*372, '#2a2d38', w=128, rot=-90), mobil(1432, s*222, 74, '#1b2a6b', '#d8232a', R9, '#d8232a')]
o += ['<g stroke="#0c0d10" stroke-width="1.5">' + confluent(1381, 538, 32, '#0c0d10', 1) + confluent(1749, -538, 32, '#0c0d10', 180) + '</g>']
o += [f'<g data-driver="{n}">' + g([g(fl, 'translate(-60 -7)'), text(nm, 'helvi', 11.5, 14, 5.5, '#17181c', w=w, skew=6)], f'translate({1388 if s > 0 else 1388} {s*366}) rotate({0 if s > 0 else 180})') + '</g>' for s in (1, -1) for n, nm, w, fl in (
    ('30', 'LAWSON', 92, [rect(0, 0, 24, 14, '#1a2a6c'), rect(0, 0, 11, 7, '#c8202c'), circ(17, 5, 1.6, '#d8232a'), circ(19, 9, 1.6, '#d8232a')]), ('41', 'LINDBLAD', 104, [rect(0, 0, 24, 14, '#1a2a6c'), rect(0, 5.5, 24, 3, '#c8202c'), rect(10.5, 0, 3, 14, '#c8202c')]))]
save('top', '-1300 -1000 5700 2000', o, "Seen from above, nose to the left: x = rearward, y = car's left.")

# ------------------------------------------------------------------ front and rear
save('front', '-1000 -1200 2000 1200', [rect(-1000, -1200, 2000, 1200, BLK), rect(-300, -690, 600, 130, NAVY), rect(-1000, -690, 700, 90, NAVY), rect(300, -690, 700, 90, NAVY), rect(-330, -1200, 660, 500, YEL), poly([(-140, -430), (140, -430), (140, -272), (-140, -272)], YEL), rect(-200, -272, 400, 272, BLK),
     ], "Seen from the front: x = car's left, y = -z.")
save('rear', '-1000 -1200 2000 1200', [rect(-1000, -1200, 2000, 1200, CARB)], "Seen from behind: x = car's right, y = -z.")

# ------------------------------------------------------------------ front wing from above
f1 = [(-967, 128, 1), (-944, 226), (-903, 325), (-866, 398), (-827, 500), (-790, 585, 1)]; te = [(-500, 600, 1), (-536, 561), (-578, 518), (-629, 445), (-674, 365), (-714, 283), (-747, 185), (-773, 60, 1)]; sp = [(-882, 85), (-859, 166), (-833, 241), (-785, 351), (-719, 453), (-660, 530), (-630, 590)]
o = [rect(-1300, -1000, 1000, 2000, CARB)]
o += both([shape([(-1000, 100, 1), *f1[1:], *te], W), line([(-972, 100), *[p[:2] for p in f1[1:]]], NAVY, 13), shape([(-790, 560, 1), (-500, 575, 1), (-480, 640, 1), (-800, 640, 1)], NAVY), line(sp, '#15161a', 3.5)])
for s in (1, -1): o += [g([text('TUDOR', 'clar', 116, 0, 40, '#101114', w=318, ls=4), tudor_shield(204 if s > 0 else -204, 4, 78, TUD)], f'translate({-766} {s*330}) rotate({90-s*28}) skewX({-s*16})')]
for s in (1, -1): o += [g([text('Cash App', 'helvb', 50, 0, 18, W, w=300)] + [], f'translate({-1196} {s*338}) rotate({90-s*20})'), cash(-1066, s*540, 78, GRN, W, 90-s*22)]
save('wing_front', '-1300 -1000 1000 2000', o, "Front wing from above: x = rearward, y = car's left.")

# ------------------------------------------------------------------ rear wing: from behind, and from above
G = lambda y: 90
o = [rect(-1000, -1200, 2000, 1200, CARB), cash(-262, -905, 84, GRN, W), text('Cash App', 'helvm', 58, 178, -878, W, w=560)]
save('wing_rear', '-1000 -1200 2000 1200', o, "Rear wing from behind: x = car's right, y = -z.")
FLX, FLT = 3925, 4035
o = [rect(3480, -700, 800, 1400, CARB), rect(FLX, -545, 240, 1090, W), rect(FLX+66, -545, 3, 1090, '#15161a'), text('TUDOR', 'clar', 74, FLX+14, 34, '#101114', w=520, rot=R9, ls=8), tudor_shield(FLX+50, -418, 82, TUD, R9), tudor_shield(FLX+50, 404, 82, TUD, R9)]
o += [cash(3700, -310, 188, GRN, W, R9), text('Cash App', 'helvb', 96, 3642, 124, W, w=566, rot=R9)]
save('wing_rear_top', '3480 -700 800 1400', o, "Rear wing from above: x = rearward, y = car's left.")


# ------------------------------------------------------------------ endplates, outer faces
def plates(R):
    s = -1 if R else 1; X = lambda x: s*x; o = [rect(-4400 if R else -1300, -1200, 5700, 1200, CARB)]
    o += [g([shape(z([(3540, 960, 1), (4160, 960, 1), (4160, 918, 1), (4020, 911), (3880, 898), (3720, 873), (3560, 834, 1), (3540, 830, 1)]), NAVY),
             shape(z([(-1120, 86, 1), (-1086, 86, 1), (-900, 82), (-750, 80), (-640, 90), (-480, 124, 1), (-400, 140, 1), (-400, 460, 1), (-1120, 460, 1)]), W), shape(z([(-1100, 460, 1), (-1010, 306, 1), (-900, 322), (-820, 326), (-740, 322), (-620, 310), (-510, 300, 1), (-380, 290, 1), (-380, 460, 1)]), NAVY)], 'scale(-1 1)' if R else '')]
    o += [visa(X(3888), -820, 152, 40, W), text('RB', 'black', 60, X(3892), -732, W, w=140), f'<g transform="translate({X(3892)} -694)" stroke="{CARB}" stroke-width="22" stroke-linejoin="round">{BULL(186, CARB, -1)}</g>', f'<g transform="translate({X(3892)} -694)">{BULL(186, W, -1)}</g>', cashapp(X(3888)-58, -627, 17, W, CARB, W, 0, .5, 100), text('FORMULA ONE TEAM', 'anb', 10, X(3884), -596, W, w=140), text('HUGO', 'anh', 25, X(3876), -545, W, w=104)]
    o += [text('Cash App', 'helvm', 64, X(-644), -210, '#15161a', w=346, rot=-2 if R else 2), rect(X(-562)-24, -336, 48, 17, '#101114')]
    return o


save('endplates_L', '-1300 -1200 5700 1200', plates(False), 'Outer faces of the left endplates, as side_L.')
save('endplates_R', '-4400 -1200 5700 1200', plates(True), 'Outer faces of the right endplates, as side_R.')
for sd, n, s in (('R', 'L', -1), ('L', 'R', 1)):                              # inner faces, seen across the car, text readable from there
    save(f'side_{sd}.*endplate_{n}', '-4400 -1200 5700 1200' if s < 0 else '-1300 -1200 5700 1200', [rect(-4400, -1200, 8800, 1200, CARB), mobil(s*3978, -570, 210, W, '#d8232a', 0, None, True), pegasus(s*4000, -672, 165, W), dyna(s*-760, -268, 400, W, s*4)], f'Inner faces of the endplates on the car\'s {n} side.')
for sd, s in (('L', 1), ('R', -1)):
    save(f'side_{sd}.fairing_{sd}', '-1300 -1200 5700 1200' if s > 0 else '-4400 -1200 5700 1200', [rect(-4400, -1200, 8800, 1200, BLK), poly([(s*1960, -900), (s*1790, -900), (s*1730, -690), (s*1960, -690)], NAVY)], 'Fairing behind the halo foot.')
save('top.fairing_*', '1500 -500 500 1000', [rect(1500, -500, 500, 1000, BLK), rect(1780, -500, 220, 1000, NAVY)], 'Fairing behind the halo foot, from above.')

# ------------------------------------------------------------------ floor boards, mirrors, halo, wheel covers
brd = lambda s: [rect(-4400 if s < 0 else -1300, -1200, 5700, 1200, CARB), circ(s*704, -320, 52, W), yugo(s*704, -323, 78, '#3c4048'), g([f'<path d="M0 -26a17 14 0 1 0 .1 0zM0 -17a8 6 0 1 1 -.1 0zM-8 0a12 9 0 1 0 .1 0zM-8 6a5 3.4 0 1 1 -.1 0z" fill="{W}" fill-rule="evenodd"/>'], f'translate({849 if s > 0 else -961} -360)'), text('OCTAVE', 'av', 26, s*905, -310, W, w=152), threat(s*996, -216, 368, W, 0)]
save('side_L.board_L', '-1300 -1200 5700 1200', brd(1), 'Floor board, left.'); save('side_R.board_R', '-4400 -1200 5700 1200', brd(-1), 'Floor board, right.')
o = [rect(-1000, -1200, 2000, 1200, CARB)]
for s in (1, -1): o += [g([f'<circle cx="-68" cy="0" r="17" fill="{W}"/><path d="M-76 -9 L-58 0 L-76 9 L-71 0Z" fill="{CARB}"/>', text('hahnair', 'avh', 26, 22, 11, W, w=130)], f'translate({s*562} -724)')]
save('front.mirror_*', '-1000 -1200 2000 1200', o, 'Mirror housings from the front.')
o = [rect(700, -900, 600, 1800, CARB)]
for s in (1, -1): o += [g([threat(0, -4, 150, W, 0, 8), tricolour(-92, 8, 186, 13)], f'translate({1010} {s*566}) rotate({-90+s*14})'), cash(988, s*262, 34, GRN, W, -90), text('Cash App', 'helvb', 11, 1022, s*262, W, w=58, rot=-90)]
save('top.mirror_*', '700 -900 600 1800', o, 'Mirror housings from above.')
o = [rect(500, -500, 1200, 1000, CARB), ford(1052, 0, 92, CARB, W, -90, None, 1.02), text('RACING', 'black', 17, 1084, 0, W, w=98, rot=-90), f'<g transform="translate(905 0) rotate(90) scale(.3)">{mark("redbullL", W, "translate(-2460 660)")}</g>', f'<g transform="translate(852 0) rotate(90)"><g transform="translate(-22 0)">{BULL(42, W, -1)}</g><g transform="translate(22 0)">{BULL(42, W)}</g></g>']
o += [text('VISA', 'helvb', 1, 0, 0, W)][:0] + [visa(1086, 138, 112, 34, W, 57), cashapp(1062, -72, 20, W, CARB, W, -72, .5, 88), text('HUGO', 'anh', 32, 1172, 224, W, w=112, rot=38), text('HUGO', 'anh', 32, 1172, -224, W, w=112, rot=-38), neft(1318, 287, 74, W, 8), neft(1318, -287, 74, W, -8)]
save('top.halo', '500 -500 1200 1000', o, 'Halo from above. Reads from behind, as the T-camera shows.')
o = [rect(-1000, -1200, 2000, 1200, CARB), f'<g transform="translate(0 -842) scale(.3)">{mark("redbullL", W, "translate(-2460 660)")}</g>', f'<g transform="translate(-17 -872)">{BULL(34, W, -1)}</g><g transform="translate(17 -872)">{BULL(34, W)}</g>'] + [xm(s*177, -846, 112, W, s*6) for s in (1, -1)]
save('front.side_pad_*', '-1000 -1200 2000 1200', [rect(-1000, -1200, 2000, 1200, W)] + [mobil(s*204, -739, 80, '#1b2a6b', '#d8232a') + pegasus(s*204, -714, 46, '#d8232a') for s in (1, -1)], 'Padding faces beside the helmet.')
save('front.halo', '-1000 -1200 2000 1200', o, 'Halo from the front.')
for sd, s in (('L', 1), ('R', -1)): save(f'side_{sd}.halo', '-1300 -1200 5700 1200' if s > 0 else '-4400 -1200 5700 1200', [rect(-4400, -1200, 8800, 1200, CARB), g([yugo(-36, 0, 72, W, True)], f'translate({s*1270} -822) rotate({s*7})')], 'Halo side.')
cov = [circ(0, 0, 260, '#0c0d10'), circ(0, 0, 236, 'none', f' stroke="{W}" stroke-width="25"'), circ(0, 0, 157, W), *[f'<path d="M0 0L{157*math.cos(a):.1f} {157*math.sin(a):.1f}" stroke="#d9dce3" stroke-width="1.6"/>' for a in [i*math.pi/5 for i in range(10)]], circ(0, 0, 64, 'none', f' stroke="{TUD}" stroke-width="4"'), circ(0, 0, 34, '#1a1b1f')]
for v in ('side_L', 'side_R'): save(f'{v}.cover', '-260 -260 520 520', cov, 'Wheel cover, origin at the hub.')
print('livery written')
