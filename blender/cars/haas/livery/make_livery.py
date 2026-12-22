"""Haas VF-26 Las Vegas artwork -> the SVG files of this folder. uv run --with numpy --with shapely --with fonttools python make_livery.py
Helpers are in art.py. Numbers are design mm read from unwrapped calibrated photos (research/cars/haas/dossier.md). _traced.json: HAAS and GR outlines; _marks.json: sponsor mark outlines."""
import json, os
import numpy as np
from art import *
from art import HERE

LOW = [(925, 392), (948, 384), (1100, 350), (1248, 319), (1420, 280), (1600, 236), (1809, 179), (2000, 160), (2200, 147), (2365, 140), (2480, 150), (2563, 172), (2610, 235), (2680, 305), (2745, 346), (2520, 383), (2592, 437), (2640, 486), (2664, 519)]
UP = [(1838, 654), (1870, 663), (1930, 669), (2000, 669), (2200, 663), (2393, 654), (2400, 645), (2600, 639), (2700, 636), (2900, 621), (3050, 607), (3180, 598), (3300, 605), (3341, 609)]
REDUP = [(1835, 643), (1870, 651), (1930, 653), (2000, 652), (2200, 647), (2393, 641), (2400, 630), (2600, 624), (2750, 619), (2900, 609), (3137, 588)]
REDLO = [(3120, 580), (2900, 591), (2720, 599), (2664, 519), (2600, 534), (2393, 571), (2200, 597), (2000, 613), (1798, 622)]
EDGE = [(-1290, 249), (-1250, 266), (-1200, 283), (-1150, 299), (-1100, 317), (-1000, 354), (-900, 387), (-800, 419), (-700, 449), (-600, 479), (-500, 509), (-400, 540), (-300, 569), (-200, 592), (-100, 607), (0, 620), (100, 633), (200, 644), (300, 652), (400, 659), (600, 667), (835, 670)]
RLOW = [(-1290, 243), (-1150, 288), (-1000, 336), (-900, 366), (-800, 396), (-700, 426), (-600, 455), (-500, 481), (-400, 506), (-300, 535), (-200, 565), (-100, 585), (0, 597), (100, 605), (200, 612), (300, 622), (385, 630)]


def ering(x, y, sy=1., rot=0):
    """E mark of the electric cut-out: red ring on white"""
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot}) scale(1 {sy})"><ellipse rx="56" ry="38" fill="{W}" stroke="#a5101a" stroke-width="4.500"/>{text("E", "avnh", 0, 0, w=42, h=44, fill="#a5101a")}</g>'


def side(sg):
    """sg 1: car's left, seen from the left. -1: right, seen from the right (svg x = -x)."""
    f = lambda x, z: (sg*x, -z); P = lambda pts, c: poly(pts, c, f); o = []; X = lambda x: sg*x
    # nose and survival cell
    top = [(x, 1100) for x in (1000, -1320)]; o.append(P([(-1320, 249)] + EDGE + [(925, 672), (1000, 672)] + top, W))
    o.append(P([(x, z+(1 if x < -900 else 5 + 4*np.clip((x+200)/800, 0, 1))) for x, z in EDGE] + [(835, 670), (780, 604), (365, 597)] + RLOW[::-1], K)); o.append(P([(x, z) for x, z in EDGE] + [(835, 662), (782, 604), (365, 597)] + RLOW[::-1], R))
    o.append(P([(505, 604), (412, 432), (500, 430), (600, 418), (650, 405), (760, 372), (865, 337), (872, 480), (872, 600), (880, 640), (905, 640), (925, 672), (835, 672), (782, 604)], W))
    o += [mark('bradesco', X(638), -633, w=292, only='w'), mark('orion', X(676), -565, w=350), text('INSURANCE', 'avnd', X(672), -510, w=308, h=22, track=.34)]
    for n, x, z, w in (('uchicago', -662, 402, 205), ('infobip', -862, 350, 175)): o.append(mark(n, X(x), -z, w=w, rot=0 if sg > 0 else 2*14.5, col=W))
    o.append(mark('fia', X(-473), -445, w=110, rot=0 if sg > 0 else 20, col=W))
    n = 'RL'[sg > 0]; v = '-1300 -1200 5700 1200' if sg > 0 else '-4400 -1200 5700 1200'
    save(f'side_{n}.chassis.svg', v, o + [P([(925, 672), (905, 640), (880, 640), (880, 0), (2400, 0), (2400, 1000), (925, 1000)], K)])
    # sidepods and engine cover: everything above the lower edge is white, black and red go on top
    o.append(P(LOW + UP[::-1][:0] + [(2715, 597), (3341, 560), (3345, 1100), (925, 1100)], W)); o.append(P([(2664, 519), (2720, 599), (3120, 582), (3400, 575), (3400, 100), (2745, 100), (2745, 346), (2520, 383), (2592, 437), (2640, 486)], K if False else C))
    o.append(P(UP + [(3400, 612), (3400, 560), (3137, 575), (2900, 590), (2715, 596)] + REDUP[::-1], K)); o.append(P(REDUP + REDLO, R)); o.append(P([(2391, 706), (2397, 672), (2411, 646), (2402, 640), (2399, 556), (2394, 600)], K))
    if sg > 0: o += [path(T['haasL'], K), path(T['grLr'], R), path(T['grLk'], K)]
    else: o += [path('M' + 'ZM'.join(' '.join(f'{u-2900:.1f},{v-700:.1f}' for u, v in Q) for Q in HA) + 'Z', K), path(T['grRr'], R), path(T['grRk'], K)]
    # roll hoop: red with RUCKUS and a straight lower edge, black slash, carbon below
    o.append(P([(1700, 1100), (1700, 850), (1791, 850), (1789, 1100)], K)); o.append(P([(1789, 1100), (1792, 855), (2101, 854), (2142, 930), (2181, 1015), (2183, 1100)], R)); o.append(P([(2183, 1100), (2181, 1015), (2142, 930), (2101, 854), (2119, 844), (2160, 928), (2194, 1020), (2194, 1100)], K))
    o.append(P([(1781, 855), (2101, 854), (2119, 844), (2085, 838), (2043, 809), (2000, 782), (1958, 758), (1925, 746), (1891, 736), (1862, 737), (1781, 746)], K))
    r = lambda b, x, z: f'<g transform="translate({X(x):.1f} {-z:.1f})">{b}</g>'; o += [r(text('RUCKUS', 'avnh', 0, 0, w=218, h=38, fill=W) + f'<rect x="-109" y="21" width="218" height="1.6" fill="{W}"/>' + text('A BELDEN BRAND', 'avnh', 62, 28.5, w=94, h=7.6, fill=W), 1994, 954), r(('' if sg > 0 else '<g transform="scale(-1 1)">') + mark('dog', 0, 0, w=72, sy=.86, col=W) + ('' if sg > 0 else '</g>'), 1840, 949)]
    if sg > 0: o.append(f'<g transform="translate({X(1836)} -1012)"><path d="M0-9L10 8H-10Z" fill="#f2c11d" stroke="{K}" stroke-width="1.6" stroke-linejoin="round"/><path d="M1.5-4L-3 3H0L-1 7L3.500 1H.6Z" fill="{K}"/></g>')
    # names on the pods
    icon = lambda x, y, h, rot=0: f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot}) scale({h/30:.3f})">' + path('M-17-12Q-17-15-14-15H14Q17-15 17-12V12Q17 15 14 15H-14Q-17 15-17 12ZM-11-9H11V-3H-11ZM-11 3H11V9H-11Z', K) + '</g>'
    a, b = ((1596, 744), (1698, 737)) if sg > 0 else ((1772, 730), (1668, 737)); o += [icon(X(a[0]), -a[1], 21, sg*3), text('emburse', 'avnd', X(b[0]), -b[1], w=148, h=16, rot=sg*3)]
    o += [mark('tenex', X(1653), -678, w=236, rot=sg*9)]; fx = 1192 if sg > 0 else 1197; o.append(text('FIX', 'avnh', X(fx), -567, w=112, h=70, rot=sg*3)); o.append(text('NETWORK', 'avnm', X(fx+2), -519, w=112, h=12, rot=sg*5))
    o.append(P([(1941, 700), (1941, 700.1), (1942, 700)], W) + ering(X(1938), -746.5, .285)); o.append(f'<path fill="none" stroke="#8d1a20" stroke-width="4" d="M{X(2043)-22} -812q0 14 22 14t22 -14"/>')
    if sg > 0: o.append(mark('trio', X(2775), -463, w=260, col=W))
    else: o += [f'<clipPath id="c1"><rect x="-1" y="0" width="1" height="1"/></clipPath>', text('m', 'avnh', X(2870), -466, w=38, h=22, fill=W), poly([(-24, 12), (-7, -1), (0, -10), (7, -1), (24, 12), (14, -9), (0, -15), (-14, -9)], W, lambda x, z: (X(2784)+x, -466-z)), poly([(-44, -8), (-14, 6), (-6, 14), (0, 6), (44, 14), (6, -2), (2, -12), (-8, -4), (-30, -12)], W, lambda x, z: (X(2697)+x, -468-z))]
    # panel joints, screws, cooling slots
    for q in ([(2000, 790), (2200, 768), (2500, 723), (2570, 712), (2612, 694), (2636, 660), (2643, 630), (2643, 500)], [(2402, 560), (2403, 448)], [(2403, 448), (2200, 480), (2017, 512), (1700, 560), (1634, 588)], [(2012, 612), (2017, 512)], [(1312, 676), (1313, 640), (1300, 580), (1280, 520), (1255, 480)], [(1440, 730), (1450, 706), (1500, 695), (1620, 687), (1800, 692), (1850, 705), (1858, 752)], [(2085, 853), (2088, 783)], [(2005, 775), (2130, 772), (2141, 748), (2130, 718), (2100, 708), (2020, 722), (2003, 745), (2005, 775)], [(1512, 657), (1634, 636), (1634, 588), (1505, 612), (1512, 657)], [(1435, 655), (1432, 612)]): o.append(line(q, f=f))
    for x, z in ((1322, 672), (1318, 625), (1300, 545), (1267, 487), (1425, 638), (1440, 600), (1490, 590), (1627, 625), (1627, 596), (1783, 605), (1786, 566), (1903, 597), (1905, 545), (2005, 588), (2008, 533), (2030, 508), (2025, 618), (2088, 861), (2107, 787), (2306, 758), (2505, 731), (2633, 685), (2650, 570), (2380, 627), (2203, 623), (2388, 522), (2385, 456), (2208, 480), (1427, 716), (1865, 714), (1618, 678), (1762, 680), (2130, 736)): o.append(dot(X(x), -z))
    o += [P([(1512, 655), (1517, 642), (1523, 613), (1514, 611)], K), P([(1573, 643), (1580, 630), (1586, 601), (1576, 603)], K)]
    save('side_%s.svg' % 'RL'[sg > 0], '-1300 -1200 5700 1200' if sg > 0 else '-4400 -1200 5700 1200', o)


icon = lambda x, y, h, rot=0: f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot}) scale({h/30:.3f})">' + path('M-17-12Q-17-15-14-15H14Q17-15 17-12V12Q17 15 14 15H-14Q-17 15-17 12ZM-11-9H11V-3H-11ZM-11 3H11V9H-11Z', K) + '</g>'


def topview():
    f = lambda x, y: (x, y); P = lambda pts, c: poly(pts, c, f); o = []; both = lambda pts: pts + [(x, -y) for x, y in pts[::-1]]
    e = [(-1281, 0), (-1278, 22), (-1262, 52), (-1235, 77), (-1200, 91), (-1150, 98), (-1050, 101), (-900, 103), (-700, 106), (-500, 113), (-300, 127), (-200, 136), (0, 151), (200, 166), (400, 180), (600, 197), (830, 217), (900, 400)]
    o.append(f'<rect x="-1320" y="-420" width="2240" height="840" fill="{R}"/>'); o.append(P(both([(x, y*1.055+1) if x > -1000 else (x, y) for x, y in e]), K)); o.append(P(both(e), W)); o.append(f'<rect x="845" y="-900" width="2500" height="1800" fill="{W}"/>')
    RIM = [(850, 176), (930, 190), (985, 204), (1045, 208), (1142, 209), (1252, 223), (1357, 240), (1392, 252), (1781, 252), (1864, 237), (1891, 222), (1958, 160), (2026, 113), (2060, 100)]                     # white and black border: rim of the cockpit, then the roll-hoop base
    o.append(P(both([(258, 0), (296, 78), (292, 128), (302, 141), (500, 150), (700, 170)] + RIM), K)); o.append(P(both([(188, 0), (245, 120), (292, 126), (470, 130), (312, 107), (258, 0)]), R))
    y1 = [(1798, 363), (2000, 356), (2196, 344), (2388, 322), (2532, 306), (2664, 286), (2800, 238), (3000, 168), (3200, 126), (3345, 112)]; y0 = [(1880, 336), (2051, 318), (2226, 290), (2388, 258), (2574, 212), (2706, 188), (2835, 152), (3010, 112), (3183, 74), (3345, 72)]
    for s in (1, -1):
        q = lambda pts: [(x, s*y) for x, y in pts]; o.append(P(q([(2664, 286), (2522, 434), (2745, 352), (2745, 760), (3400, 760), (3400, 60)] + y0[::-1][:4] + [(2706, 200)]), C)); o.append(P(q(y1[:7] + [(3137, 142), (3010, 124)] + [(2835, 164), (2706, 198), (2574, 222), (2388, 270), (2226, 300), (2051, 328), (1880, 345)]), R)); o.append(P(q([(1838, 345)] + y0 + [(3345, 82), (3183, 84), (3010, 124), (2835, 164), (2706, 198), (2574, 222), (2388, 270), (2226, 300), (2051, 328), (1880, 345)]), K))
        o += [f'<g transform="translate(1190 {s*251}) rotate({180*(s > 0) + s*3.6})">' + mark('orion', 0, 0, w=194) + text('INSURANCE', 'avnd', -9.5, 24, w=183, h=13, track=.45) + '</g>', icon(1147, s*(451 if s > 0 else 312), 21, -90), text('emburse', 'avnd', 1148, s*(371 if s > 0 else 392), w=122, h=17, rot=-90), text('COMMSCOPE', 'avnm', 1074, s*371, w=146, h=18, rot=-90), text('an Amphenol company', 'avnm', 1092, s*371 - 22, w=94, h=6, rot=-90)]
        o.append(ering(1938, s*193, 1, 180*(s < 0)))
        o += [line([(1262, s*560), (1258, s*470), (1266, s*330), (1272, s*285)], f=f), line([(1405, s*380), (1470, s*408), (1560, s*413), (1700, s*405)], '#5b5e63', 2.4, f)]; o += [dot(x, s*y) for x, y in ((1272, 434), (1364, 511), (1391, 389), (1435, 394), (1622, 519), (1718, 512), (1610, 437), (1727, 422), (1870, 408))]
        o += [P(q([(1511, 352), (1520, 390), (1523, 478), (1513, 482)]), K), P(q([(1573, 368), (1583, 402), (1587, 484), (1576, 486)]), K), line(q([(1510, 350), (1634, 366), (1634, 484), (1505, 484), (1510, 350)]), f=f)]
    # engine cover seen from above: roll hoop red, slash, white spine
    save('top.airbox.svg', '-1300 -1000 5700 2000', [f'<rect x="1600" y="-200" width="187" height="400" fill="{K}"/><rect x="1787" y="-200" width="394" height="400" fill="{R}"/><rect x="2181" y="-200" width="13" height="400" fill="{K}"/><rect x="2194" y="-200" width="300" height="400" fill="{W}"/>'])
    # nose marks, read from the front: up = rearward
    t = lambda s, x: f'<g transform="translate({x} 0) rotate(90)">{s}</g>'
    o += [t(f'<circle r="17" fill="none" stroke="{R}" stroke-width="3.4"/>' + haas(0, 0, 1, fill='none') + path('M-9 9L-4-9H0L-2-2H5L8-10H12L6 9H2L4 2H-3L-5 9Z', R), -1254), t(mark('playngo', 0, 0, w=150), -1196), t(haas(0, 0, 106, 24), -1137), t(text('COMMSCOPE', 'avnm', 0, 0, w=156, h=19) + text('an Amphenol company', 'avnm', 20, 18, w=112, h=6), -1077), t(text('PIRELLI', 'avnh', 4, 6, w=140, h=17) + path('M-77-15H70Q80-15 80-8Q80-1 70-1H-62V14H-77ZM-62-11V-5H68Q74-5 74-8T68-11Z', K), -1016),
          t(text('Mphasis', 'avnm', 14, -4, w=116, h=22) + text('The Next Applied', 'avnm', 14, 20, w=110, h=7, fill='#70747a') + path('M-76-2L-60-20-50-20-64-3-54 9-62 18ZM-58 8L-45-7-54-18-46-26-33-8-52 16Z', K), -936), t(mark('orion', 0, -6, w=156) + text('INSURANCE', 'avnd', 0, 18, w=150, h=8, track=.5), -864), t(text('UChicago', 'avnd', 16, -9, w=110, h=16) + text('Medicine', 'avnd', 14, 14, w=106, h=16) + path('M-76-18H-46V2Q-46 16-61 21Q-76 16-76 2ZM-72-6H-50V1H-72Z', K), -803), t(mark('zoomex', 0, 0, w=162), -738), t(mark('hic', 0, -8, w=166) + text('Your Trading Edge', 'avnm', 0, 28, w=158, h=9), -648),
          t(f'<rect x="-71" y="-56" width="142" height="111" fill="{R}"/>' + path('M-26-20Q-24-46 4-46Q30-46 32-26L24-24Q22-38 4-38Q-14-38-17-20Q-6-12 8-14L30-22 32-14Q16-4-2-5Q-20-7-26-20ZM-6 0H1V14H-6ZM5-1H12V14H5Z', W) + text('bradesco', 'avnh', 0, 34, w=116, h=19, fill=W), -519), t(f'<rect x="-71" y="-62" width="142" height="124" fill="{R}"/>' + path('M-71 2H-32L6-72H28L4-26H30L54-72H76L38 22H16L30-10H4L-12 22H-34L-26 10H-71Z', W) + haas(0, 44, 130, 27, fill=W), -369)]
    fl = ''.join(f'<rect x="-78" y="{-42+i*6.6:.1f}" width="156" height="3.4" fill="{"#b3202c" }"/>' for i in range(13)); o.append(t(fl + '<rect x="-78" y="-42" width="62" height="44" fill="#1f2a4d"/>' + ''.join(f'<circle cx="{-73+j*7}" cy="{-38+i*6}" r="1.2" fill="{W}"/>' for i in range(7) for j in range(8)), -234)); o.append(t(gr(-46, 0, 42) + text('TOYOTA', 'avnd', 44, -16, w=66, h=11) + text('GAZOO', 'avnd', 41, 0, w=60, h=11) + text('Racing', 'avnd', 40, 16, w=58, h=11), -72))
    o.append(f'<g data-driver="87">{t(mark("n87", 0, 0, w=250), 84)}</g><g data-driver="51">{t(mark("n51", 14, 0, h=206), 84)}</g>')
    for s in (1, -1): o += [line([(-157, 0), (-157, s*126), (125, s*130), (236, s*92)], '#4a4d52', 2, f)] + [dot(x, s*y) for x, y in ((-147, 116), (-28, 118), (120, 118), (-144, 52), (263, 72))]
    o += [f'<circle cx="640" cy="98" r="40" fill="#f3d21b"/><path fill="{R}" d="M640 58a40 40 0 0 1 40 40h-40z"/><path fill="{W}" d="M600 98a40 40 0 0 1 40-40v40l-22 34a40 40 0 0 1-18-34z"/><circle cx="622" cy="98" r="11" fill="{K}"/>']; o += [f'<g transform="translate(876 {s*75}) rotate(-90)">{gr(-29, 0, 23)}{text("TOYOTA", "avnd", 24, -8, w=44, h=6.6, fill=W)}{text("GAZOO", "avnd", 21, 0, w=38, h=6.6, fill=W)}{text("Racing", "avnd", 20, 8, w=36, h=6.6, fill=W)}</g>' for s in (1, -1)]
    save('top.svg', '-1300 -1000 5700 2000', o)


def fronts():
    o = [poly([(-1000, 330), (1000, 330), (1000, 1000), (-1000, 1000)], W), poly([(-300, 700), (300, 700), (300, 1100), (-300, 1100)], K), poly([(-230, 196), (230, 196), (230, 345), (-230, 345)], C), poly([(-112, 243), (112, 243), (112, 600), (-112, 600)], R), poly([(-100, 256), (100, 256), (112, 600), (-112, 600)], W)]; save('front.svg', '-1000 -1200 2000 1200', o)
    for s, n in ((1, 'L'), (-1, 'R')):
        save(f'front.mirror_{n}.svg', '-1000 -1200 2000 1200', [text('VELLAMO', 'avnm', s*(570 if s > 0 else 594), -738, w=104, h=14, fill=W), text('@VellamoWater', 'avnm', s*(570 if s > 0 else 594), -723, w=52, h=6, fill='#c9ccd0')]); save(f'top.mirror_{n}.svg', '-1300 -1000 5700 2000', [f'<g transform="translate(1046 {s*575}) rotate({-113 if s > 0 else -67})">' + text('Mphasis', 'avnd', 14, 0, w=100, h=24, fill=W) + path('M-76-2L-60-20-50-20-64-3-54 9-62 18ZM-58 8L-45-7-54-18-46-26-33-8-52 16Z', W, extra='transform="translate(-10 2) scale(.72)" ') + '</g>'])
        save(f'top.mirror_arm_{n}.svg', '-1300 -1000 5700 2000', [f'<g transform="translate(980 {s*246}) rotate(-90)">' + text('FIX', 'avnh', 0, -8, w=74, h=36, fill=W) + text('NETWORK', 'avnm', 0, 21, w=74, h=11, fill=W) + '</g>'])


def boards():
    for s, n in ((1, 'L'), (-1, 'R')):
        v = '-1300 -1200 5700 1200' if s > 0 else '-4400 -1200 5700 1200'
        LION = [(-24, 14), (-16, 26), (0, 31), (14, 27), (22, 16), (24, 2), (18, -10), (6, -12), (2, -4), (8, 2), (6, 10), (-4, 12), (-8, 4), (-4, -4), (-14, -2), (-20, 4)]
        save(f'side_{n}.board_{n}.svg', v, [text('MGM', 'avnh', s*687, -383, w=100, h=40, fill=W), text('REWARDS', 'avnd', s*687, -352, w=98, h=12, fill=W), poly(LION, W, lambda x, z: (s*689+x, -430-z)), f'<circle cx="{s*667}" cy="-295" r="9" fill="{W}"/>' + text('HIC', 'avnh', s*667, -295, w=12, h=6, fill=K), mark('zoomex', s*966, -307, w=318, h=None, col=W, rot=0)])


def halo():
    for s, n in ((1, 'L'), (-1, 'R')): save(f'top.susp_tag_{n}.svg', '-1300 -1000 5700 2000', [f'<g transform="translate(-42 {s*372}) rotate({-90 - s*5.7})">' + mark('dog', -92, -1, h=34, col=W) + text('RUCKUS', 'avnh', 22, 1, w=150, h=23, fill=W) + '</g>'])
    LINE = [(780, 764), (821, 767), (856, 777), (885, 787), (914, 798), (963, 817), (1010, 832), (1070, 840), (1130, 843)]      # white above, black below: video side view, photo 01
    tr = lambda b, x, y, a: f'<g transform="translate({x} {y}) rotate({a})">{b}</g>'
    for s, n in ((1, 'L'), (-1, 'R')):
        v = '-1300 -1200 5700 1200' if s > 0 else '-4400 -1200 5700 1200'; f = lambda x, z: (s*x, -z); blk = poly([(600, 760)] + LINE + [(1130, 600), (600, 600)], K, f)
        zone = f'<g transform="translate({s*788} -706)"><path fill="{W}" fill-rule="evenodd" d="M-38-31L38-29V-20L-37-22ZM-34-28V-25L34-23V-26Z"/>' + text('z', 'round', -28, 3, w=16, h=17, fill=W) + f'<g fill="none" stroke="{W}"><circle cx="-8" cy="1" r="11" stroke-width="2.6"/><circle cx="-8" cy="1" r="6.500" stroke-width="2"/></g><circle cx="-8" cy="1" r="3" fill="{W}"/>' + text('ne', 'round', 20, 3, w=33, h=17, fill=W) + '</g>'
        save(f'side_{n}.halo.svg', v, [f'<rect x="{-1300 if s < 0 else 600}" y="-1000" width="700" height="500" fill="{W}"/>', blk, zone])
        save(f'side_{n}.halo_out.svg', v, [f'<rect x="{-4400 if s < 0 else 900}" y="-1000" width="3500" height="500" fill="{W}"/>', blk, mark('playngo', s*1428, -816, w=132, rot=5*s)])
    SG = lambda f_: mark('singha', 0, -20, w=50, sy=.78) + text('SINGHA', 'opt', 0, 8, w=80, h=13) + text('CORPORATION', 'avnm', 0, 19, w=72, h=4, track=.2)
    V = [(0, 764), (9, 778), (14, 800), (21, 818), (38, 832), (78, 842), (400, 842)]; blk = poly(V + [(400, 500), (-400, 500)] + [(-y, z) for y, z in V[:0:-1]], K, lambda y, z: (y, -z))
    save('rear.halo.svg', '-1000 -1200 2000 1200', [f'<rect x="-400" y="-1000" width="800" height="700" fill="{K}"/>']); save('top.halo.svg', '-1300 -1000 5700 2000', [f'<rect x="780" y="-200" width="600" height="400" fill="{W}"/><rect x="600" y="-200" width="180" height="400" fill="{K}"/>', tr(SG(0), 975, 4, 90)])
    # on the hoop, read by the driver and the T-camera
    save('top.halo_out.svg', '-1300 -1000 5700 2000', [f'<rect x="900" y="-500" width="1400" height="1000" fill="{W}"/>', tr(SG(0), 975, 4, 90), haas(1155, 160, 82, 20, rot=-126), mark('playngo', 1109, 16, w=108, rot=-90), mark('hic', 1141, -117, w=80, rot=-68), text('Your', 'avnm', 1165, -153, h=6, w=17, rot=-57), text('Trading Edge', 'avnm', 1181, -163, h=6, w=50, rot=-57), text('TENEX.AI', 'avnm', 1295, -268, w=93, h=14, rot=-23)])
    save('front.halo.svg', '-1000 -1200 2000 1200', [f'<rect x="-400" y="-1000" width="800" height="600" fill="{W}"/>', blk])
    save('front.halo_out.svg', '-1000 -1200 2000 1200', [f'<rect x="-400" y="-1000" width="800" height="600" fill="{W}"/>', blk] + [mark('orion', s*198, -880, w=98, rot=s*9.3) for s in (1, -1)])
    save('rear.halo_in.svg', '-1000 -1200 2000 1200', [gr(-34, -872, 24), text('TOYOTA', 'avnd', 26, -882, w=52, h=8, fill=W), text('GAZOO', 'avnd', 23, -872, w=46, h=8, fill=W), text('Racing', 'avnd', 21, -862, w=42, h=8, fill=W)])
    # 45 degree ramp of the headrest: HIC in green and white; rookie label on the rear pad
    hc = lambda y: f'<g transform="translate({y} -704)">' + mark('hic', 0, 0, w=84, col=W) + poly([(-42, -16), (-14, -16), (-14, 16), (-42, 16)], 'none', lambda x, z: (x, -z)) + text('Your Trading Edge', 'avnm', 2, 23, w=82, h=6, fill=W) + '</g>'
    save('front.headrest.svg', '-1000 -1200 2000 1200', [hc(s*204) for s in (1, -1)])
    save('top.headrest.svg', '-1300 -1000 5700 2000', [f'<g data-driver="51">' + tr(f'<rect x="-17" y="-5" width="34" height="10" fill="{W}"/>' + text('ROOKIE', 'avnh', 0, 0, w=28, h=6, fill=R), 1728, 22, -90) + '</g>'])
    # foot of the roll hoop: driver's name, round badge, front part of the E mark
    for s, n in ((1, 'L'), (-1, 'R')):
        bg = f'<g transform="translate(1818 {s*180}) rotate({180*(s < 0)})"><circle r="24" fill="#26282b"/><circle r="22" fill="none" stroke="#8b8f94" stroke-width="1.200"/>' + text("ENE'S", 'avnh', 0, -14, w=24, h=6, fill='#b9bcc0') + text('MACHINE', 'avnh', 0, 14, w=30, h=6, fill='#b9bcc0') + mark('dog', 0, 0, w=24, col='#b9bcc0') + '</g>'
        save(f'top.pedestal_{n}.svg', '-1300 -1000 5700 2000', [bg, ering(1938, s*193, 1, 180*(s < 0))] + [f'<g data-driver="{d}">{text(nm, "avnd", 1822, s*135, h=12, w=w, rot=180*(s < 0), fill=W)}</g>' for d, nm, w in (('87', 'O. BEARMAN', 112), ('51', 'R. CÂMARA', 103))])
        save(f'side_{n}.pedestal_{n}.svg', '-1300 -1200 5700 1200' if s > 0 else '-4400 -1200 5700 1200', [ering(s*1938, -746.5, .285)])


def frontwing():
    f = lambda x, y: (x, y); d = lambda P: [(x, y-11) for x, y in P]; o = []; P = lambda q, c: o.append(poly(d(q), c, f))
    # car's right: white flaps with black and red GR
    P([(-945, -122), (-944, -150), (-930, -240), (-900, -345), (-860, -440), (-838, -475), (-812, -500), (-765, -545), (-715, -545), (-712, -470), (-722, -440), (-765, -340), (-800, -260), (-832, -180), (-838, -118)], W); P([(-762, -530), (-735, -530), (-780, -417), (-772, -392), (-750, -445), (-741, -415), (-788, -305), (-815, -390)], K)
    P([(-814, -381), (-788, -305), (-775, -330), (-765, -330), (-795, -255), (-805, -278), (-838, -322)], R); P([(-917, -134), (-892, -205), (-825, -230), (-812, -245), (-835, -180), (-840, -118), (-870, -118), (-860, -152)], R)
    P([(-808, -118), (-800, -165), (-775, -245), (-745, -312), (-700, -412), (-685, -450), (-660, -545), (-552, -545), (-560, -468), (-600, -400), (-650, -310), (-700, -235), (-750, -160), (-782, -110)], W); P([(-676, -545), (-654, -545), (-650, -480), (-650, -435), (-665, -385), (-715, -280), (-740, -227), (-752, -258), (-733, -302), (-695, -390), (-684, -430), (-684, -480)], K)
    P([(-745, -312), (-733, -300), (-752, -258), (-740, -227), (-717, -278), (-710, -268), (-745, -170), (-750, -155), (-772, -112), (-790, -112), (-755, -228), (-774, -250)], R)
    # car's left
    P([(-940, 200), (-935, 235), (-920, 300), (-900, 365), (-870, 440), (-845, 505), (-825, 560), (-805, 650), (-700, 650), (-648, 590), (-690, 510), (-710, 460), (-740, 380), (-770, 320), (-800, 235), (-805, 200)], W); P([(-890, 200), (-885, 235), (-865, 290), (-838, 347), (-800, 352), (-745, 372), (-770, 320), (-800, 235), (-812, 215), (-804, 303), (-830, 297), (-850, 240), (-858, 200)], K)
    P([(-828, 350), (-770, 360), (-745, 372), (-735, 395), (-760, 392), (-805, 405)], R); P([(-740, 420), (-730, 435), (-712, 480), (-695, 510), (-665, 565), (-680, 560), (-705, 545), (-722, 518), (-737, 590), (-758, 525), (-752, 480)], R)
    P([(-792, 200), (-785, 235), (-760, 300), (-735, 360), (-700, 440), (-690, 465), (-655, 545), (-632, 650), (-558, 650), (-560, 597), (-562, 510), (-575, 465), (-620, 380), (-665, 300), (-700, 240), (-718, 200)], W); P([(-772, 200), (-765, 235), (-745, 290), (-720, 350), (-698, 395), (-672, 405), (-693, 355), (-720, 290), (-742, 235), (-752, 200)], K)
    P([(-735, 354), (-720, 352), (-698, 396), (-672, 407), (-692, 355), (-678, 354), (-650, 420), (-630, 465), (-612, 510), (-600, 540), (-602, 565), (-615, 578), (-638, 582), (-655, 545), (-660, 531), (-650, 532), (-641, 525), (-643, 510), (-685, 416), (-708, 415)], R)
    # mainplane: black, white wedge along the leading edge, HIC Your Trading Edge
    P([(-1172, -245), (-1062, -650), (-1030, -650), (-1036, -606), (-1022, -600), (-1090, -420)], W); P([(-1140, 340), (-1048, 660), (-1034, 660), (-1008, 632), (-1060, 500)], W)
    for x, y, a, n, w in ((-1016, -470, 109, 'h', 130), (-1066, -300, 109, 't', 160), (-1088, 292, 64, 'h', 150), (-1002, 482, 66, 't', 180)):
        o.append(mark('hic', x, y-11, w=w, rot=a, col=W) if n == 'h' else f'<g transform="translate({x} {y-11}) rotate({a})">{text("Your", "avnm", -w*.29, -12, h=17, w=w*.36, fill=W)}{text("Trading Edge", "avnm", 0, 14, h=17, w=w*.94, fill=W)}</g>')
    save('wing_front.svg', '-1300 -1000 5700 2000', o)


def rearwing():
    o = [f'<rect x="3540" y="-600" width="560" height="1200" fill="{R}"/>']; k = 1.117; o.append(path(''.join('M' + ' '.join(f'{3772+v*1.02:.1f},{-658+u*k:.1f}' for u, v in P) + 'Z' for P in FLAT), W)); o += [f'<rect x="{a}" y="-600" width="{b-a}" height="1200" fill="{K}"/>' for a, b in ((3540, 3597), (3862, 3908), (3966, 3990), (4008, 4060))]; save('wing_rear_top.svg', '-1300 -1000 5700 2000', o)
    save('wing_rear.svg', '-1000 -1200 2000 1200', [f'<rect x="-600" y="-1000" width="1200" height="150" fill="{W}"/>', haas(40, -904, 840, 66, fill=R), f'<rect x="-600" y="-868" width="1200" height="118" fill="{C}"/>'])
    for s, n in ((1, 'L'), (-1, 'R')): save(f'side_{n}.rw_pod.svg', '-1300 -1200 5700 1200' if s > 0 else '-4400 -1200 5700 1200', [text('exein', 'avnd', s*3682, -970, w=112, h=27, fill=W), dot(s*3682-74, -968, 13, W), dot(s*3682-74, -968, 5, K)])


def endplates():
    for s, n, m in ((1, 'L', 'R'), (-1, 'R', 'L')):
        v = '-1300 -1200 5700 1200' if s > 0 else '-4400 -1200 5700 1200'; f = lambda x, z: (s*x, -z); P = lambda q, c: poly(q, c, f)
        fw = [P([(-1055, 100), (-1055, 288), (-1035, 302), (-968, 331), (-915, 358), (-845, 398), (-800, 430), (-500, 430), (-503, 360), (-628, 143), (-628, 100)], W), P([(-628, 143), (-503, 360), (-500, 408), (-420, 160), (-420, 143)], K), P([(-606, 143), (-497, 327), (-483, 270), (-450, 200), (-428, 158), (-430, 143)], R),
              f'<g transform="translate({s*-1018 if s > 0 else 1018} -203)">' + path('M-6-32H52L24 20H54L48 33H-6L24-18H-6Z' if s > 0 else 'M-52-32H6L-22 20H8L2 33H-52L-22-18H-52Z', K) + '</g>', f'<g fill="none" stroke="{K}" transform="translate({s*-906} -205)"><circle r="59" stroke-width="4"/><circle r="42" stroke-width="2.6"/><circle r="22" stroke-width="2"/><circle r="13" fill="{K}"/></g>']
        fw.append(text('ne', 'avnh', -752 if s > 0 else 752, -204, w=104, h=62)) if s > 0 else fw.append(text('ne', 'avnh', 752, -204, w=104, h=62)); bx = -900 if s > 0 else 872; fw += [f'<rect x="{bx-126}" y="-291" width="252" height="29" fill="{K}"/>', text('WARNING: This product contains nicotine.', 'helv', bx, -282, w=226, h=8, fill=W), text('Nicotine is an addictive chemical.', 'helv', bx, -270, w=176, h=8, fill=W)]
        if s < 0:                                                              # right side: the word still reads left to right, so z and the rings swap ends
            fw = fw[:3] + fw[-3:] + [f'<g transform="translate(757 -203)">' + path('M-52-32H6L-22 20H8L2 33H-52L-22-18H-52Z', K) + '</g>', f'<g fill="none" stroke="{K}" transform="translate(842 -205)"><circle r="59" stroke-width="4"/><circle r="42" stroke-width="2.6"/><circle r="22" stroke-width="2"/><circle r="13" fill="{K}"/></g>', text('ne', 'avnh', 950, -204, w=104, h=62)]
        rw = [f'<rect x="{min(s*3500, s*4200)}" y="-960" width="700" height="720" fill="{K}"/>', P([(3573, 895), (3580, 905), (3595, 911), (4020, 911), (4048, 906), (4103, 904), (4104, 758), (4096, 728), (4066, 690), (4056, 650), (4052, 600), (4040, 505), (4026, 440), (4010, 378), (3998, 366), (3792, 347), (3772, 356), (3735, 430), (3700, 470), (3668, 545), (3655, 600), (3640, 650), (3612, 700), (3584, 755), (3574, 800)], W), mark('playngo', s*3854, -827, w=436), mark('singha', s*3855, -552, w=330), text('SINGHA', 'opt', s*3882, -386, w=196, h=34, rot=s*-3), text('CORPORATION', 'optm' if 'optm' in L.FONTS else 'avnm', s*3886, -352, w=196, h=10, rot=s*-3)]
        save(f'endplates_{n}.svg', v, fw + rw)
        # inner faces of the opposite endplates, seen from this side
        inn = [P([(-1055, 100), (-1055, 430), (-420, 430), (-420, 100)], R), P([(-1055, 288), (-1035, 302), (-968, 331), (-915, 358), (-845, 398), (-800, 430), (-1055, 430)], K), text('Mphasis', 'avnd', s*-672 + 14, -320, w=190, h=42, fill=W), text('The Next Applied', 'avnm', s*-672 + 14, -276, w=170, h=13, fill=W), path('M-76-2L-60-20-50-20-64-3-54 9-62 18ZM-58 8L-45-7-54-18-46-26-33-8-52 16Z', W, extra=f'transform="translate({s*-672 - 34} -318) scale(1.5)" '), f'<rect x="{min(s*3500, s*4200)}" y="-960" width="700" height="720" fill="{C}"/>']; save(f'side_{n}.*endplate_{m}.svg', v, inn)


side(1); side(-1); topview(); fronts(); boards(); halo(); frontwing(); rearwing(); endplates()
json.dump({'base': C, 'drivers': {'87': {'code': 'BEA'}, '51': {'code': 'CAM'}}, 'default_finish': [.32, 0],
  'parts': {'mirror_*': {'base': K}, 'mirror_arm_*': {'base': K}, 'board_*': {'base': C}, 'halo': {'base': W}, 'halo_out': {'base': W}, 'halo_in': {'base': K, 'views': ['rear']}, 'pedestal_*': {'base': C, 'views': ['top', 'side_L', 'side_R']}, 'headrest': {'base': K, 'views': ['front', 'top']}, 'airbox': {'general': True}, 'chassis': {'general': True}, 'rw0': {'base': C, 'views': ['wing_rear_top', 'top']}, 'cover': {'base': '#0d0e10', 'views': []}, 'susp_tag_*': {'base': C, 'views': ['top']}, 'fw_footplate_*': {'base': C, 'views': []}, 'fw_diveplane_*': {'base': C, 'views': []}, 'fw[012]*': {'base': K}, 'rw[012]': {'base': C}, 'rw_tip_*': {'base': K, 'views': []}, 'rw_pod': {'base': K}},
  'bias': {'body': {'side_L': 5, 'side_R': 5, 'front': .7}, 'chassis': {'side_L': 1.05, 'side_R': 1.05, 'front': .42}, 'fin': {'side_L': 3, 'side_R': 3}, 'airbox': {'side_L': 1.9, 'side_R': 1.9, 'front': .4}, 'halo_out': {'top': 1.1, 'front': 1.7, 'side_L': 1., 'side_R': 1.}, 'halo': {'front': 1.6}, 'pedestal_*': {'top': 3}, 'headrest': {'front': 1.5}},
  'finish': {W: [.3, 0], K: [.34, 0], R: [.3, 0], C: [.48, 0]},
}, open(os.path.join(HERE, 'livery.json'), 'w'), indent=1)
print(len([q for q in os.listdir(HERE) if q.endswith('.svg')]), 'svg files')
