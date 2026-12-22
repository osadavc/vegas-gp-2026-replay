"""Draws the Las Vegas 2026 artwork of the FW48 into this folder. uv run --with fonttools python blender/cars/williams/livery/_draw.py
Positions: design-frame mm. LV = read from Las Vegas photos, CG = official plan render of the livery, ST = studio photos (marks that kept their place).
Side heights are written as read against the studio car; g() and m() level them like shape.level()."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..')]
from _marks import put, p, line, circ, fit, burst, MARKS
import shape
S = shape.S; C = S['chassis']; T = S['body']['tracks']; WB = shape.WB; lev = shape.lev
BLUE, LIGHT, WHITE, BLACK, CARBON, SILVER, COPPER = '#2c22dc', '#5ab8f5', '#eef1f6', '#08090c', '#131519', '#d3d7dd', '#c9761a'
RIB, PURPLE, KBLUE, YELLOW, VIOLET = '#8d4a0c', '#5b3fc4', '#15187c', '#f0c22c', '#2a34b8'


def lerp(t, x):
    t = sorted((float(q[0]), float(q[1])) for q in t)
    if x <= t[0][0]: return t[0][1]
    for a, b in zip(t, t[1:]):
        if x <= b[0]: return a[1] + (b[1]-a[1])*(x-a[0])/max(b[0]-a[0], 1e-9)
    return t[-1][1]


rng = lambda a, b, n: [a + (b-a)*i/(n-1) for i in range(n)]
poly = lambda P, c, **k: p('M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in P) + 'Z', c, **k)


def smooth(P, n=6):
    """Catmull-Rom points through P."""
    Q = [P[0]] + list(P) + [P[-1]]; o = []
    for i in range(1, len(Q)-2):
        a, b, c, d = Q[i-1:i+3]
        for j in range(n): t = j/n; o.append(tuple(.5*(2*b[k] + (c[k]-a[k])*t + (2*a[k]-5*b[k]+4*c[k]-d[k])*t*t + (3*b[k]-a[k]-3*c[k]+d[k])*t**3) for k in (0, 1)))
    return o + [tuple(P[-1])]


def svg(name, box, body): open(os.path.join(HERE, name + '.svg'), 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}">\n{body}\n</svg>\n')


key = lambda x: lerp(C['top'], x) - lerp(C['r_top'], x)*.95 - 5                   # keyline: just under the shoulder of nose and chassis (design heights)
SIDE = {1: '-1300 -1200 5700 1200', -1: '-4400 -1200 5700 1200'}


# lines read from the Las Vegas photos through their solved cameras (measure/cameras.json), in design mm
LOW = [(985, 632), (1400, 612), (1500, 607), (1600, 603), (1740, 597), (1880, 592), (2000, 597), (2112, 593), (2250, 591), (2402, 592), (2528, 592), (2656, 602), (2780, 594), (2908, 582), (3150, 540), (3400, 528)]          # lower edge of the blue engine cover
PANEL = [(1102, 584), (1200, 590), (1300, 592), (1450, 593), (1600, 590), (1700, 581), (1800, 569), (1900, 551), (2000, 526), (2104, 499), (2200, 476), (2300, 455), (2400, 438), (2500, 423), (2600, 410), (2700, 401), (2812, 397)]      # upper edge of the light panels
UNDER = [(1102, 584), (1140, 512), (1210, 470), (1300, 440), (1400, 408), (1500, 374), (1600, 332), (1700, 290), (1800, 254), (1900, 233), (2000, 219), (2100, 212), (2250, 209), (2400, 209), (2600, 214), (2720, 224), (2800, 238), (2877, 257)]
DIV = [(2104, 499), (2010, 446), (1935, 407), (1868, 376), (1800, 349), (1698, 314), (1640, 300)]
TAIL = [(2590, 700), (2590, 770), (2640, 850), (2690, 935), (2750, 975), (2790, 1100)]                                          # black airbox in front of this line, blue behind it


# carbon weave, coarse enough for the texture (about 6 texels a repeat)
TWILL = '<defs><pattern id="twill" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(38)"><rect width="9" height="9" fill="#101215"/><path d="M0 0h4.5v4.5h-4.5ZM4.5 4.5h4.5v4.5h-4.5Z" fill="#24272d"/></pattern></defs>'


def sides():
    for s, nm in ((1, 'L'), (-1, 'R')):
        raw = lambda P, c, **k: poly([(s*x, -z) for x, z in P], c, **k); g = lambda P, c, **k: raw([(x, z - lev(x)) for x, z in P], c, **k)
        m = lambda n, x, z, w=None, h=None, rot=0, **k: put(n, s*x, lev(x) - z, w, h, s*rot, **k); d = lambda n, x, z, w=None, h=None, rot=0, **k: put(n, s*x, -z, w, h, s*rot, **k); o = ''
        # nose and survival cell
        o += g([(-1260, 150), (-1260, 440), (-529, 660), (1100, 780), (1100, 100), (0, 100)], BLACK)
        X = rng(-479, 1000, 40); o += raw([(x, key(x)) for x in X] + [(1000, 780), (-479, 660)], BLUE)
        X = rng(-1262, 985, 60); o += raw([(x, key(x)+10) for x in X[:22]] + [(x, key(x)+5) for x in X[:22]][::-1], BLUE)
        o += raw([(x, key(x)+6) for x in X] + [(x, key(x)-8) for x in X][::-1], WHITE)
        o += d('wilkinson', -826, 223, w=180, b=BLACK) + d('nmc', -420, 368, w=150, rot=-15) + d('fia_disc', 118, 500, h=76) + d('gulf', 242, 486, h=108)
        o += d('stephens', 700, 497, w=402) + d('brillio', 806, 610, w=164)
        # engine cover: chrome blue
        o += raw(LOW + [(3400, 1200), (1774, 1200), (1640, 1200), (985, 780)], BLUE)
        o += d('claude', 1699, 668, w=348) + d('kraken', 2106, 666, w=303) + d('wilkinson', 3151, 843, w=184, b=BLUE)
        o += raw([(1985, 800), (1985, 1120)] + TAIL[2:][::-1] + [(2640, 800)], BLACK)
        # sidepod: light blue and white panels, black divider, carbon round them
        top, bot, div = smooth(PANEL, 4), smooth(UNDER, 4), smooth(DIV, 4)
        o += raw([(900, 640), (1700, 640), (2000, 600), (2400, 540), (3400, 540), (3400, 100), (900, 100)], CARBON)
        o += raw([q for q in top if q[0] <= 2104] + div + [q for q in bot if q[0] <= 1636][::-1], LIGHT) + raw([q for q in top if q[0] >= 2104] + [(2836, 380), (2862, 330), (2877, 257)] + [q for q in bot if q[0] >= 1636][::-1] + div[::-1], WHITE)
        o += raw([(2812, 397), (2836, 380), (2862, 330), (2877, 257), (3400, 257), (3400, 397)], CARBON) + line('M' + 'L'.join(f'{s*x:.1f} {-z:.1f}' for x, z in div), 11, BLACK)
        o += d('barclays', 1593, 482, w=574, rot=1.5, b=LIGHT) + d('komatsu', 2370, 332, w=726, rot=3.1, c=KBLUE)
        svg('side_' + nm, SIDE[s], o)
        # airbox: ribbed copper band to x 2025, woven carbon, then gloss black and blue behind the silver A
        a = raw([(1700, 1120), (3000, 1120), (3000, 700), (1700, 700)], CARBON) + poly([(s*2340, -700), (s*2490, -1120), (s*3000, -1120), (s*3000, -700)], BLACK) + raw(TAIL + [(3000, 1100), (3000, 700)], BLUE)
        a += raw([(1700, 1120), (2024, 1120), (2024, 720), (1700, 720)], COPPER) + ''.join(p(f'M{s*(1818+15.8*i)-3:.1f} -1120h6V-700h-6Z', RIB) for i in range(13)) + g([(1838, 962), (1852, 962), (1845, 975)], YELLOW)
        svg(f'side_{nm}.airbox', SIDE[s], a + d('duracell', 2202, 912, w=286, b=BLACK))
        # halo side: airia, KEEPER, Claude at the foot, driver name and flag
        flag = lambda c, d: f'<g data-driver="{d}">' + fit({'23': 'Albon', '55': 'Sainz'}[d], 'avb', 1637 if s > 0 else -1687, -754, 50, 14, WHITE) + ''.join(p(f'M{1691 if s > 0 else -1713} {y-754}h22v{h}h-22Z', q) for y, h, q in c) + '</g>'
        svg(f'side_{nm}.halo', SIDE[s], d('keeper', 1305, 825, w=132, rot=7) + m('claude', 872, 727, w=66) + flag([(0, 15, '#c8202e'), (2.5, 10, '#ffffff'), (5, 5, '#2b2f77')], '23') + flag([(0, 15, '#c8202e'), (4, 7, '#f5c518')], '55'))
        # endplates, seen from outside
        split = [(3500, 690), (3618, 703), (3700, 716), (3800, 738), (3980, 782), (4153, 824), (4200, 836)]
        rw = g([(3500, 1000), (4200, 1000)] + split[::-1], VIOLET) + g(split + [(4200, 380), (3500, 380)], WHITE) + g([(4122, 990), (4160, 990), (4160, 830), (4122, 826)], BLACK)
        rw += m('komatsu', 3866, 892, w=468) + m('estrella', 3888, 634, w=270) + g([(3700, 440), (4200, 440), (4200, 380), (3700, 380)], CARBON)
        svg(f'endplates_{nm}', SIDE[s], g([(-1100, 440), (-380, 440), (-380, 60), (-1100, 60)], CARBON) + d('betway', -856, 229, w=257) + d('jackpot', -853, 138, w=343) + rw)
        # boards: ZOOX over KEEPER outside, BNY inside
        svg(f'side_{nm}.board_{nm}', SIDE[s], raw([(600, 520), (1400, 520), (1400, 60), (600, 60)], CARBON) + d('zoox', 828, 382, w=258, c='#dfe3ea') + d('keeper', 900, 269, w=424))
        svg(f'side_{"R" if s > 0 else "L"}.board_{nm}', SIDE[-s], poly([(-s*600, -520), (-s*1400, -520), (-s*1400, -60), (-s*600, -60)], CARBON) + put('bny', -s*930, -330, w=290))

        for q, (x0, x1) in {'f': (1040, 1326), 'e': (1326, 1500), 'a': (1500, 2110), 'b': (2110, 2420), 'c': (2420, 2760), 'd': (2760, 2920)}.items():      # inner wall behind the pod channel: covers what the side view of the outer panel throws on it
            c, h = (x0+x1)/2, 560; X = rng(x0, x1, 12); top_ = [(s*(x-c), -(lerp(LOW, x) - h)) for x in X]
            svg(f'decal_wall_{q}_{nm}', f'{-(x1-x0)/2} -130 {x1-x0} 260', poly(top_ + [(s*(x1-c), h - 585 if q == 'f' else 130), (s*(x0-c), h - 585 if q == 'f' else 130)], BLUE if q == 'f' else BLACK))
        # the silver A over cover, shelf and airbox and the Gulf disc at the pod's rear: laid on from half above, which is square to both faces
        A1 = [(2592, 462), (2614, 432), (2640, 393), (2656, 351), (2655, 316), (2640, 283), (2509, 279), (2503, 295), (2513, 330), (2540, 375), (2572, 445)]; A2 = [(2650, 606), (2672, 604), (2697, 575), (2742, 515), (2772, 462), (2800, 408), (2829, 368), (2850, 335), (2864, 307), (2853, 289), (2735, 285), (2712, 298), (2693, 343), (2660, 380), (2640, 418), (2630, 470), (2622, 512), (2636, 585)]
        f = lambda P: smooth([(s*(x - 2680), 417 - w) for x, w in P + P[:1]], 5)
        svg(f'decal_A_{nm}', '-220 -220 440 440', ''.join(poly(f(q), SILVER, stroke=BLACK, stroke_width=30, stroke_linejoin='round') for q in (A1, A2)) + ''.join(poly(f(q), SILVER) for q in (A1, A2)))
        svg(f'decal_gulf_{nm}', '-130 -130 260 260', put('gulf', 0, 0, w=212, h=236))
        svg(f'side_{nm}.mirror_{nm}', SIDE[s], g([(900, 900), (1300, 900), (1300, 600), (900, 600)], LIGHT))
        svg(f'side_{nm}.headrest', SIDE[s], g([(1300, 900), (1900, 900), (1900, 500), (1300, 500)], BLACK))
        for q in ('fw', 'rw'): svg(f'side_{"R" if s > 0 else "L"}.{q}_endplate_{nm}', SIDE[-s], poly([(-s*4400, -1200), (-s*4400, 0), (s*1300, 0), (s*1300, -1200)], CARBON) + put('airia', s*598, -272, w=272) + put('nuveen', -s*3880, -750, w=300))


def top():
    box = '-1300 -1000 5700 2000'; both = lambda f: f(1) + f(-1); sym = lambda P, c: poly(P + [(x, -y) for x, y in P[::-1]], c); hw = lambda x: lerp(C['half_width'], x)
    o = TWILL + poly([(-1300, -400), (1000, -400), (1000, 400), (-1300, 400)], BLACK)
    r = 58; e = hw(-430) - r; o += p(f'M{-479+r} -400H1100V400H{-479+r}V{hw(-430):.0f}A{r} {r} 0 0 1 -479 {e:.0f}V{-e:.0f}A{r} {r} 0 0 1 {-479+r} {-hw(-430):.0f}Z', BLUE)      # blue starts with rounded corners (LV)
    for n, x, w in (('w_logo', -1184, 44), ('pirelli', -1075, 122), ('zoox', -991, 130), ('vast', -898, 132), ('brillio', -800, 118), ('betway', -701, 134), ('claude_mono', -608, 142), ('komatsu', -519, 172)): o += put(n, x, 0, w=w, rot=90, c='#dfe3ea' if n == 'zoox' else WHITE, b=BLACK)
    o += put('gulf', -368, 0, h=150, rot=90) + put('bny', -184, 0, w=206, rot=90) + put('luxury', 296, 0, w=262, rot=90, c='#d9deea')
    o += p('M12 -72H-56Q-84 -70 -84 -42V42Q-84 70 -56 72H12Z', BLACK) + ''.join(circ(x, y, 3.4, '#8f96a3') for x in (-70, -10) for y in (-56, 0, 56) if (x, y) != (-70, 0))      # bolted cover ahead of the number (LV, race)
    o += ''.join(f'<g data-driver="{d}">' + put('n' + d, 91, 0, w=202, h=162, rot=90) + '</g>' for d in ('23', '55'))
    # black shield with ATLASSIAN towards the nose and the A behind it
    o += p('M500 -102Q500 -110 508 -110H545L737 -28Q754 0 737 28L545 110H508Q500 110 500 102Z', BLACK) + put('atlassian', 526, 0, w=196, h=26, rot=90) + put('atl_a', 640, 0, w=170, h=176, rot=90, c=SILVER)
    o += put('badge', 740, 123, h=80, rot=0) + both(lambda s: put('komatsu', 901, s*129, w=166, rot=-90))
    # cockpit sides: light blue strip outside, black pad inside, both read from inside the car (LV)
    def strip(s):
        t = 180 if s > 0 else 0; Q = [(1069, 200), (1069, 292), (1411, 362), (1411, 271)]; i = [(1411, 150), (1069, 150)]
        return poly([(x, s*y) for x, y in Q[:1] + Q[3:] + i], BLACK) + poly([(x, s*y) for x, y in Q], LIGHT) + line(f'M1318 {s*254}L1312 {s*330}', 1.6, '#2f7fa8') + put('claude', 1302, s*204, w=164, rot=t + s*3.5) + put('barclays', 1238, s*266, w=206, rot=t + s*11.3, b=LIGHT)
    # sidepods and engine cover (LV): chrome front and a narrow chrome line outside, carbon edge, gloss black channel, chrome cover
    o += poly([(985, -760), (3400, -760), (3400, 760), (985, 760)], CARBON)
    front = smooth([(985, 330), (1060, 385), (1100, 425), (1146, 467), (1200, 522), (1250, 562), (1295, 600), (1350, 624), (1400, 635), (1450, 640), (1565, 640), (1710, 633), (1845, 626), (1959, 610), (2082, 582), (2196, 540), (2310, 498)])
    chan = smooth([(1457, 366), (1420, 412), (1379, 432), (1342, 444), (1318, 462), (1310, 487), (1320, 520), (1342, 550), (1364, 577), (1384, 604), (1410, 619), (1450, 626), (1500, 628), (1620, 622), (1757, 613), (1887, 602), (2054, 570), (2196, 526), (2310, 488), (2600, 424), (2812, 366), (2900, 340), (3400, 236)]); inner = smooth([(3400, 220), (3345, 226), (3150, 255), (2908, 291), (2676, 319), (2551, 334), (2377, 362), (2250, 382), (2126, 395), (2000, 399), (1900, 400), (1740, 392), (1638, 382), (1457, 366)])
    o += poly([(1050, -760), (2700, -760), (2700, 760), (1050, 760)], 'url(#twill)')
    o += both(lambda s: poly([(x, s*y) for x, y in [(985, 0)] + front + [(3400, 236), (3400, 0)]], BLUE)) + both(lambda s: poly([(x, s*y) for x, y in chan + inner], BLACK))
    o += both(strip) + both(lambda s: put('estrella_line', 1190, s*394, h=102, w=152, rot=-90 - s*10, b=BLUE))
    o += both(lambda s: poly([(1782, s*196), (1782, s*216), (1802, s*206)], YELLOW)) + both(lambda s: put('e_ring', 2040, s*208, h=100, rot=0 if s > 0 else 180))
    for d, t, w in (('23', 'Alex', 80), ('55', 'Carlos', 98)):
        for s in (1, -1): o += f'<g data-driver="{d}"><g transform="translate(1896 {s*218}) rotate({0 if s > 0 else 180})"><rect x="-65" y="-27" width="130" height="54" rx="27" fill="#eeb63a"/>' + fit(t, 'avd', -w/2, -13, w, 28, '#3a2c10', cap=t[0]) + '</g></g>'
    svg('top', box, o); svg('top.fin', box, poly([(1700, -60), (2690, -60), (2690, 60), (1700, 60)], BLACK) + poly([(2690, -60), (3500, -60), (3500, 60), (2690, 60)], BLUE))
    svg('top.airbox', box, TWILL + poly([(1700, -300), (3000, -300), (3000, 300), (1700, 300)], BLACK) + poly([(2655, -300), (3000, -300), (3000, 300), (2655, 300)], BLUE) + poly([(1700, -300), (2420, -300), (2420, 300), (1700, 300)], 'url(#twill)') + poly([(1700, -300), (2024, -300), (2024, 300), (1700, 300)], COPPER) + ''.join(p(f'M{1815+15.8*i:.1f} -300h6v600h-6Z', RIB) for i in range(13)))
    # halo, read from behind (T-camera view); order from the race video, placed on the standard halo
    h = put('team', 1131, -4, w=90, rot=-90)
    h += put('kraken', 1200, 147, w=143, rot=-90-33) + put('kraken', 1201, -155, w=141, rot=-90+33.5) + put('bny', 1303, -260, w=102, rot=-30.6)
    h += both(lambda s: poly([(1389, s*200), (1428, s*200), (1428, s*350), (1389, s*350)], '#e8841e') + put('duracell', 1507, s*301, w=125, h=22, rot=(180 if s > 0 else 0) + s*4, b=BLACK))
    svg('top.halo', box, h); svg('top.halo_in', box, h)
    svg('top.headrest', box, poly([(1300, -300), (1900, -300), (1900, 300), (1300, 300)], BLUE) + poly([(1505, -196), (1900, -196), (1900, 196), (1505, 196)], BLACK))      # black round the back of the helmet (LV, from above)
    for s, nm in ((1, 'L'), (-1, 'R')):
        svg(f'top.mirror_{nm}', box, poly([(950, 0), (1300, 0), (1300, s*760), (950, s*760)], BLACK) + put('betway', 1080, s*588, w=152, rot=-111 if s > 0 else -65))
        svg(f'top.stay_{nm}', box, poly([(900, 0), (1300, 0), (1300, s*800), (900, s*800)], BLACK) + put('vast', 1056, s*362, w=112, rot=-90))
        fl = poly([(-1300, 0), (-300, 0), (-300, s*900), (-1300, s*900)], CARBON); A = put('atl_a', -738, s*286, w=140, h=128, rot=90 - s*22)      # the A runs over both flaps
        svg(f'top.fw1_{nm}', box, fl + put('atlassian', -806, s*300, w=366, h=44, rot=90 - s*21.8) + A); svg(f'top.fw2_{nm}', box, fl + A)
    le = [(q[0], q[1]) for q in S['front_wing']['elements'][0] if q[0] >= 0]; edge = [(lerp(le, y) + 7, y) for y in (0, 116, 250, 340, 490, 600, 645)]; back = smooth([(-845, 400), (-869, 344), (-900, 308), (-937, 284), (-1030, 246), (-1100, 209), (-1150, 168), (-1184, 128), (-1192, 60), (-1190, 0)])
    svg('top.fw0', box, poly([(-1300, -900), (-300, -900), (-300, 900), (-1300, 900)], CARBON) + both(lambda s: poly([(x, s*y) for x, y in edge + [(-690, 645), (-690, 400)] + back], WHITE)) + both(lambda s: put('kraken', -1030, s*362, w=345, h=66, rot=90 - s*17.7, c=PURPLE)))
    rw = lambda c: poly([(3400, -700), (4300, -700), (4300, 700), (3400, 700)], c); svg('wing_rear_top', box, rw(CARBON) + put('atlassian', 3936, 0, w=930, h=128, rot=90))
    face = p('M-700 -1000H700V-740H-700Z', LIGHT)
    for n in ('rw1', 'rw2', 'rw_tip_L', 'rw_tip_R'): svg('bottom.' + n, box, rw(LIGHT)); svg('rear.' + n, '-1000 -1200 2000 1200', face + (put('barclays', 0, -861, w=934, h=97, b=LIGHT) if n[2] in '12' else ''))


def wishbones(): svg('top.wishbone', '-1300 -1000 5700 2000', ''.join(put('claude', 22, s*352, w=262, rot=90) for s in (1, -1)))


def front():
    box = '-1000 -1200 2000 1200'; z = key(-1250); svg('front', box, p(f'M-120 {-z-60:.1f}H120V-100H-120Z', BLACK) + p(f'M-120 {-z-10:.1f}H120V{-z-5:.1f}H-120Z', BLUE) + p(f'M-120 {-z-5.5:.1f}H120V{-z+6.5:.1f}H-120Z', WHITE))
    zm = sum(S['mirrors']['z'])/2
    for s, nm in ((1, 'L'), (-1, 'R')): svg(f'front.mirror_{nm}', box, poly([(s*400, -900), (s*760, -900), (s*760, -640), (s*400, -640)], LIGHT) + put('barclays', s*588, -zm, w=150, b=LIGHT))
    svg('front.headrest', box, p('M-320 -900H320V-480H-320Z', BLUE))
    svg('decal_face', '-40 -30 80 60', p('M-3 -25C-1 -28 3 -28 5 -25L32 15C35 20 33 23 28 23H-29C-34 23 -36 20 -33 15Z', BLACK) + put('atl_a', 1, -6, w=32, h=27, c='#c9ced6') + put('atlassian', 0, 15.5, w=50, h=6.5))      # A on the faces beside the helmet
    svg('decal_airia', '-60 -20 120 40', put('airia', 0, 0, w=104))
    svg('decal_strut', '-40 -40 80 80', put('atl_a', 0, -11, w=48, h=30) + arch('atlassian', 0, 8, 58, 36, 0))
    svg('front.airbox', box, p('M-300 -1100H300V-740H-300Z', BLACK))


def small():
    """Parts that would otherwise take the paint of the big views: sidepod inlet lips and the foot of the bodywork stay carbon, the flap tags yellow."""
    b = {'top': '-1300 -1000 5700 2000', 'front': '-1000 -1200 2000 1200', 'side_L': SIDE[1], 'side_R': SIDE[-1]}
    for v, box in b.items():
        x, y, w, h = map(float, box.split())
        for part, c in (('inlet_lip', CARBON), ('fw_tag', '#e6e21c')): svg(f'{v}.{part}', box, f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
    svg('decal_foot', '-1200 -210 2400 420', f'<rect x="-1200" y="-210" width="2400" height="420" fill="{CARBON}"/>')


def cockpit():
    """Black rim and front pad of the cockpit opening with nuveen on it, laid on from above so that the rolled lip is covered too."""
    o = C['opening']; h = lambda x: lerp(o['half_width'], x); x0 = o['x0']; f = [(x0 - 46 + 300*(1-math.cos(a)), (h(1300)+4)*math.sin(a)) for a in rng(0, math.pi/2, 14)]; q = f + [(x, h(x) + 6) for x in (1300, 1500, 1740)]
    q = [(x-1370, y) for x, y in q]; svg('decal_cockpit', '-400 -240 800 480', poly(q + [(x, -y) for x, y in q[::-1]], BLACK) + put('nuveen', x0 - 22 - 1370, 0, w=104, rot=-90, c='#c9ced6'))


_clip = [0]


def arch(n, x, y, w, R, rot=0, m=18, **q):
    """A mark bent along a circle: R > 0 is a rainbow (centre below the letters), R < 0 a smile. x, y = middle of the word."""
    o = f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.2f})">'; d = w/m
    for i in range(m):
        c = (i - (m-1)/2)*d; _clip[0] += 1; k = f'ar{_clip[0]}'; e = d/2 + abs(d*.03)
        o += f'<clipPath id="{k}"><rect x="{-e:.2f}" y="{-w:.1f}" width="{2*e:.2f}" height="{2*w:.1f}"/></clipPath><g transform="rotate({math.degrees(c/R):.3f} 0 {R:.1f})"><g clip-path="url(#{k})"><g transform="translate({-c:.2f} 0)">{put(n, 0, 0, w, **q)}</g></g></g>'
    return o + '</g>'


def wheels():
    """Race wheels (LV): rounded white ring with purple roulette fields and JACKPOT CITY; dark dish inside with an orange ring round the nut, segmented at the rear."""
    r0, r1 = 166, 209; rm = (r0+r1)/2; o = circ(0, 0, 250, '#0b0c0f') + circ(0, 0, r1, '#e9e6f2') + circ(0, 0, r0, '#0b0c0f'); num = '0 32 15 19 4 21 2 25 17 34 6 27'.split()
    for i in range(36):
        d = 10*i + 5
        if 60 < d % 180 < 120: continue
        o += f'<g transform="rotate({d}) translate(0 {-rm})">' + (p('M-16 -16H16L13.5 16H-13.5Z', '#7b62cf') if i % 2 else '') + fit(num[i % 12], 'avb', -7, -8, 14, 16, '#ffffff' if i % 2 else '#6a4fc6') + '</g>'
    for side in (90, 270):
        for j, ch in enumerate('JACKPOT CITY'):
            if ch != ' ': o += f'<g transform="rotate({side + (j-5.5)*5.1:.1f}) translate(0 {-rm})">' + fit(ch, 'avb', -6 if ch != 'I' else -2, -9, 12 if ch != 'I' else 4, 18, '#5a3dbd') + '</g>'
    f = o + circ(0, 0, 79, '#ff4a12') + circ(0, 0, 54, '#0b0c0f') + '<g transform="rotate(68) translate(0 -122)"><rect x="-19" y="-9" width="38" height="18" rx="9" fill="#e6d21c"/></g>'
    r = o + '<circle r="67" fill="none" stroke="#ff4a12" stroke-width="22" stroke-dasharray="28 7.08"/>'
    for n in 'LR': svg(f'side_{n}.cover', '-260 -260 520 520', f); svg(f'side_{n}.bowl', '-260 -260 520 520', r)


def helmets():
    """Flat art for _helmets.py: side wrap (x = (az+180)*k, y = (90-el)*k, az + = driver's left) and the crown from above (centre 1060,220, visor at the bottom)."""
    k = 880/360; ax, ey = lambda a: (a+180)*k, lambda e: (90-e)*k; W = lambda P, c: poly([(ax(a), ey(e)) for a, e in P], c); m = lambda n, a, e, w, rot=0, **q: put(n, ax(a), ey(e), w*k, None, rot, **q)
    crown = lambda n, side, e, w, **q: put(n, 1060 + side*(90-e)*k, 213, w*k, None, -108 if side > 0 else 108, **q); band = lambda e0, e1, a0, a1, c: W([(a0, e0), (a1, e0), (a1, e1), (a0, e1)], c)
    strip = band(14, 24, -47, 47, LIGHT) + ''.join(band(14, 24, *sorted((s*47, s*55)), '#e8782a') + band(13, 25, *sorted((s*55, s*98)), '#0b0c10') + m('duracell', s*74, 19, 30, b='#0b0c10') for s in (1, -1)) + m('barclays', 0, 19, 58, b=LIGHT)
    N, G = '#17122c', '#2f3048'
    o = f'<rect width="1240" height="440" fill="{N}"/>' + strip + W([(-34, -16), (34, -16), (30, -60), (-30, -60)], G) + m('claude_mono', 0, -29, 24) + m('kraken_icon', 0, -41, 20) + fit('kraken', 'avd', ax(-10), ey(-47), 20*k, None, WHITE)
    for s in (1, -1):
        o += m('newera', s*46, -26, 13) + W([(s*30, -47), (s*62, -40), (s*62, -46), (s*30, -53)], WHITE) + W([(s*34, -56), (s*100, -45), (s*100, -51), (s*34, -60)], WHITE) + m('estrella', s*80, -28, 26, rot=-14*s)
        o += line('M' + 'L'.join(f'{ax(s*a):.1f} {ey(e):.1f}' for a, e in smooth([(84, 10), (66, -2), (61, -18), (64, -34)])), 6, WHITE)
        q = lambda P, c: W([(s*a, e) for a, e in P], c)                             # white back and ladder, read from three Las Vegas photos
        o += q([(144, 33.5), (180, 33.5), (180, -36), (126, -36), (134, -14), (143, -2)], WHITE) + q([(103, 27), (152, 28), (152, 20.5), (105, 21)], WHITE) + q([(106, 17), (150, 17), (150, 10), (108, 10)], WHITE) + q([(108, -5), (145, -3), (143, -9.5), (108, -10)], WHITE)
        o += q([(101, 27), (107.5, 27), (112, -28), (105, -28)], WHITE) + q([(114, 17), (119.5, 17), (122, -30), (116, -30)], WHITE) + q([(56, 12), (62, 22), (84, 24), (90, 18), (84, 11), (66, 9)], '#6d1526')
    o += circ(1060, 220, 60*k, N) + f'<ellipse cx="1060" cy="{220 + 9*k:.1f}" rx="{36*k:.1f}" ry="{34*k:.1f}" fill="#1b2fd6"/>' + arch('komatsu', 1060 + 2*k, 220 + 20*k, 66*k, 43*k, 180)
    for s in (1, -1): az = math.radians(s*95); o += arch('a_atlassian', 1060 + 51*k*math.sin(az), 220 + 51*k*math.cos(az), 72*k, -51*k, -s*95)
    o += f'<g transform="translate({1060 - 2*k:.1f} {220 - 31.5*k:.1f}) rotate(180) skewX(-26)">' + fit('55', 'avb', -11.5*k, -5*k, 24*k, 9.5*k, '#e3203a') + p(f'M{-19*k:.1f} {3*k:.1f}H{-9*k:.1f}V{4.6*k:.1f}H{-19*k:.1f}Z', '#e3203a') + '</g>'
    o += f'<g transform="translate({1060 + 1*k:.1f} {220 - 41.5*k:.1f}) rotate(180) scale(1.15)">' + p('M-16 -4C-4 6 12 6 22 -6C18 12 -2 16 -16 -4Z', '#ef4a22') + p('M-16 -4C-20 -5 -22 -8 -22 -11L-19 -10C-18 -7 -15 -7 -13 -5Z', '#3f9b3a') + '</g>'
    o += p('M' + 'L'.join(f'{1060 + x*k:.1f} {220 - y*k:.1f}' for x, y in [(0, 49.5), (22, 48.5), (34, 46), (38, 60), (0, 62), (-38, 60), (-34, 46), (-22, 48.5)]) + 'Z', WHITE)
    svg('_helmet_55', '0 0 1240 440', o)
    w = '#e9ebf1'; o = f'<rect width="1240" height="440" fill="{w}"/>' + strip + W([(-13, 24), (13, 24), (11, 44), (-11, 44)], w) + W([(-34, -18), (34, -18), (30, -60), (-30, -60)], '#c3c8d2') + m('claude', 0, -29, 22, c='#15171c') + m('kraken_icon', 0, -44, 18, c='#15171c')
    for s in (1, -1): o += m('estrella', s*80, -30, 26, rot=-14*s) + m('newera', s*46, -28, 12, c='#15171c') + line('M' + 'L'.join(f'{ax(s*a):.1f} {ey(e):.1f}' for a, e in smooth([(120, 6), (104, -4), (100, -22), (108, -36)])), 7, '#15171c') + W([(s*128, 26), (s*150, 20), (s*146, -18), (s*134, -8)], '#1c2f9c')
    # crown: white forehead with a large black A over the word and a dark stroke on each side (front photo, LV), blue cap behind it
    o += circ(1060, 220, 60*k, w) + circ(1060, 220 - 4*k, 33*k, '#15297f') + put('komatsu', 1060, 220 - 3*k, 48*k, rot=180) + put('n23', 1060, 220 - 45*k, 20*k, 9*k, rot=180, c='#1c2f9c') + crown('a_atlassian', 1, 47, 50, c='#15171c') + crown('a_atlassian', -1, 47, 50, c='#15171c')
    o += put('atl_a', 1060, 220 + 45*k, 21*k, 17*k, c='#101216') + arch('atlassian', 1060, 220 + 58*k, 27*k, -58*k, c='#101216')
    for s in (1, -1): o += line('M' + 'L'.join(f'{1060 + s*a*k:.1f} {220 + b*k:.1f}' for a, b in smooth([(15, 33), (17, 44), (19, 55), (15.5, 62)])), 2.6*k, '#4b4e57')
    svg('_helmet_23', '0 0 1240 440', o)


# marks on the inner, camera-side face of the halo: name, centre (design mm), width, angle; laid on along the line to the T-camera
INNER = [('betway', (1184, 3, 872), 66, 0, {}), ('wilkinson', (1202, 103, 867), 47, 6, {}), ('brillio', (1202, -101, 867), 49, -11, {}), ('keeper', (1303, 220, 849), 62, 31, {}), ('zoox', (1280, -204, 855), 78, -22, {'c': '#8f959f'})]


def inner():
    out = []; cam = (1865, 115, 1089)
    for n, at, w, rot, q in INNER:
        svg(f'decal_in_{n}', f'{-w*.6:.0f} -26 {w*1.2:.0f} 52', put(n, 0, 0, w=w, **q)); v = [a - b for a, b in zip(cam, at)]; out.append({'file': f'decal_in_{n}.svg', 'at': list(at), 'dir': [round(c/math.hypot(*v), 4) for c in v], 'rot': rot, 'size': [round(w*1.2), 52], 'depth': 34, 'min_facing': .05, 'parts': ['halo', 'halo_in']})
    return out


def config():
    B = {'fw_tag': '#e6e21c', 'body': BLACK, 'chassis': BLACK, 'inlet_lip*': CARBON, 'airbox': BLACK, 'fin': BLUE, 'headrest': BLUE, 'halo': BLACK, 'halo_in': BLACK, 'mirror_*': BLUE, 'fw0': CARBON, 'cover': '#0b0c0f', 'bowl': '#0b0c0f', 'stay_*': BLACK, 'wishbone': CARBON}
    json.dump({'base': CARBON, 'scale': .8, 'colors': {}, 'parts': {k: {'base': v} for k, v in B.items()}, 'default_finish': [.30, 0.], 'finish': {BLUE: [.15, .68], SILVER: [.27, .6], COPPER: [.3, .8], CARBON: [.42, 0.], BLACK: [.16, 0.], LIGHT: [.26, 0.]},
               'bias': {'rw1': {'rear': 3.}, 'rw2': {'rear': 3.}, 'halo': {'top': 1.15, 'side_L': 1., 'side_R': 1.}, 'halo_in': {'top': 3.}}, 'decals': [{'file': 'decal_cockpit.svg', 'at': [1370, 0, 690], 'dir': 'top', 'size': [800, 480], 'depth': 75, 'min_facing': -2, 'parts': ['chassis']}] + [{'file': f'decal_wall_{q}_{n}.svg', 'at': [(x0+x1)/2, s*y, 560], 'dir': d, 'size': [x1-x0, 260], 'depth': e, 'min_facing': .3, 'parts': ['body', 'chassis']}
                          for n, s, d in (('L', 1, 'left'), ('R', -1, 'right')) for q, x0, x1, y, e in (('f', 1040, 1326, 372, 125), ('e', 1326, 1500, 388, 125), ('a', 1500, 2110, 392, 140), ('b', 2110, 2420, 388, 76), ('c', 2420, 2760, 345, 66), ('d', 2760, 2920, 300, 62))]
                          + [{'file': f'decal_A_{n}.svg', 'at': [2680, s*190, 780], 'dir': [0, s, 1], 'size': [440, 440], 'depth': 95, 'min_facing': .1, 'parts': ['body', 'airbox']} for n, s in (('L', 1), ('R', -1))]
                          + [{'file': f'decal_gulf_{n}.svg', 'at': [2890, s*318, 452], 'dir': [0, s, .75], 'size': [260, 260], 'depth': 110, 'min_facing': .05, 'parts': ['body']} for n, s in (('L', 1), ('R', -1))] + inner() + [{'file': 'decal_strut.svg', 'at': [978, 0, 853], 'dir': [-1, 0, .06], 'size': [80, 80], 'depth': 60, 'min_facing': .05, 'parts': ['halo', 'halo_in']}] + [{'file': 'decal_airia.svg', 'at': [1153, s*171, 860], 'dir': [-.72, s*.69, .1], 'rot': -s*6, 'size': [120, 40], 'depth': 45, 'min_facing': .1, 'parts': ['halo']} for s in (1, -1)] + [{'file': 'decal_face.svg', 'at': [1488, s*207, 724], 'dir': 'front', 'size': [80, 60], 'depth': 40, 'min_facing': .2, 'parts': ['chassis', 'headrest']} for s in (1, -1)] + [{'file': 'decal_foot.svg', 'at': [2200, s*560, 125], 'dir': 'top', 'size': [2400, 420], 'depth': 70, 'min_facing': .02, 'parts': ['body']} for s in (1, -1)], 'drivers': {'23': {'code': 'ALB'}, '55': {'code': 'SAI'}}}, open(os.path.join(HERE, 'livery.json'), 'w'), indent=1)


if __name__ == '__main__': sides(); top(); wishbones(); front(); small(); cockpit(); wheels(); helmets(); config(); print(len([f for f in os.listdir(HERE) if f.endswith('.svg') and f[0] != '_']), 'artwork files')
