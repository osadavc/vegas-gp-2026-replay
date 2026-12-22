"""Engine-cover circuit graphic, redrawn by hand from race_11_left_high.jpg. Units: 1 = 0.605 mm; X runs rearward from x 2000, Y runs down the skin (a 45-degree view from the side and above)."""
import re
import random
W, H, MM = 2000, 1020, .605
def rect(x, y, w, h, c, o=1): return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{c}"' + (f' opacity="{o:.2f}"/>' if o < 1 else '/>')
def pl(p, w=4.6, c='#fff', o=1): return '<polyline points="' + ' '.join(f'{x:.1f},{y:.1f}' for x, y in p) + f'" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"' + (f' opacity="{o:.2f}"/>' if o < 1 else '/>')
def node(x, y, r=8, c='#fff', w=5): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{c}" stroke-width="{w}"/>'
COL = dict(mist='#b9c6d4', ice='#dfe9f5', plum='#7a3fd0', violet='#6a3fe0', pink='#f08cc8', mag='#e0118a', amber='#ff9a4a', yel='#ffe07a', white='#ffffff', navy='#3a46a8', grey='#8f8a9c', green='#e6f0a8')
DEFS = ''.join(f'<radialGradient id="g_{k}"><stop offset="0" stop-color="{v}"/><stop offset=".45" stop-color="{v}" stop-opacity=".62"/><stop offset="1" stop-color="{v}" stop-opacity="0"/></radialGradient>' for k, v in COL.items())
PAL = '2c1440 33103c 1f1838 2a3a86 3a2a4a 3f6fd0 b00d6a c01078 a50f72 c8148a e01890 f045a8 f0a06a ffc08a 9a6a74 b99aa6 e6a6d4 f3c2e2 8a5a6a 3a2030 4a2440 f5a070 ffe27a 8a1a50 a81860 5a2038 d08a50 dfe4a0 8a5050 c9c08a ffffff 5a2a6a 4a3050 e860b0 9a50e0 6038d8 8a60e8 8a90e0 c3cfdb cdd8e4 6a3fe0 8c4a5c d9a0c8 f4ecff'.split()
DEFS += ''.join(f'<linearGradient id="f_{c}"><stop offset="0" stop-color="#{c}" stop-opacity="0"/><stop offset=".22" stop-color="#{c}"/><stop offset=".7" stop-color="#{c}"/><stop offset="1" stop-color="#{c}" stop-opacity="0"/></linearGradient><radialGradient id="g_{c}"><stop offset="0" stop-color="#{c}"/><stop offset=".5" stop-color="#{c}" stop-opacity=".66"/><stop offset="1" stop-color="#{c}" stop-opacity="0"/></radialGradient>' for c in PAL)
def glow(k, x, y, a, b, o=1): return f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{a:.1f}" ry="{b:.1f}" fill="url(#g_{k})" opacity="{o:.2f}"/>'
def streak(x, y, w, h, c, o=1): return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="url(#f_{c})" opacity="{o:.2f}"/>'
def light(R, clouds, n, sx=1., sy=1.):
    """Motion-blurred light: each cloud (x, y, rx, ry, colour, strength) is a soft glow plus feathered streaks in its own colour and its neighbours'."""
    o = [glow(c, x, y, rx*1.25, ry*1.5, min(1, k*1.18)) for x, y, rx, ry, c, k in clouds]; q = [glow(c, x, y, rx*.8, ry*.85, min(1, k*.7)) for x, y, rx, ry, c, k in clouds if c not in ('c3cfdb', 'cdd8e4', '8a90e0')]
    for x, y, rx, ry, c, k in clouds:
        if c in ('c3cfdb', 'cdd8e4', '8a90e0'): continue
        for _ in range(max(3, int(n*rx*ry/6000))):
            w = rx*R.uniform(.3, 1.3); h = R.choice([3, 4, 6, 9, 14, 20])*sy; q.append(streak(x + R.gauss(0, rx*.5) - w/2, y + R.gauss(0, ry*.5) - h/2, w, h, R.choice([c]*5 + ['33103c', 'ffffff', 'e01890', '2c1440', 'f3c2e2']), R.uniform(.45, .95)*min(1, k)))
    R.shuffle(q); return o + q


def bus(R, x, y, n, st, seg, sg, w, c, o, ends=.35):
    """n parallel traces with matched 45-degree bends."""
    s = ''
    for i in range(n):
        k = i*st*.414*sg; yy = y + i*st; q = [(x + R.uniform(0, 14), yy), (x + seg[0] - k, yy), (x + seg[0] + seg[1] - k, yy + sg*seg[1]), (x + seg[0] + seg[1] + seg[2] + k, yy + sg*seg[1])]
        if len(seg) > 3: q += [(q[-1][0] + seg[3], q[-1][1] - sg*seg[3]), (q[-1][0] + seg[3] + seg[4], q[-1][1] - sg*seg[3])]
        s += pl(q, w, c, o)
        if R.random() < ends: s += f'<circle cx="{q[-1][0]+5:.1f}" cy="{q[-1][1]:.1f}" r="4.2" fill="none" stroke="{c}" stroke-width="2.6" opacity="{o}"/>'
    return s


def cover():
    R = random.Random(11); U = R.uniform; at = lambda x, y, rx, ry, c, k=1.: (x/.75+45, (y-178)/.75, rx/.75, ry/.75, c, k)       # clouds in pixels of the photo crop
    o = light(R, [at(480, 195, 210, 60, 'c3cfdb', .7), at(800, 275, 260, 70, 'cdd8e4', .8), at(1010, 350, 150, 50, 'c3cfdb', .5), at(1400, 555, 110, 60, '8a90e0', .5), at(1390, 685, 80, 34, '8a90e0', .55), at(330, 330, 120, 40, 'cdd8e4', .6),
        at(290, 500, 80, 32, '9a6a74', .75), at(290, 555, 110, 34, 'b99aa6', .8), at(700, 325, 75, 28, '3a2a4a', .75), at(480, 400, 130, 38, '2c1440', .95), at(630, 365, 100, 40, '2a3a86', .85), at(470, 370, 90, 18, '3f6fd0', .5), at(560, 425, 110, 34, '33103c', .95), at(590, 390, 70, 24, '1f1838', .8), at(470, 408, 40, 12, '8a5050', .8),
        at(400, 470, 60, 22, '4a2440', .8), at(450, 512, 120, 26, 'b00d6a', 1), at(600, 512, 95, 34, 'c01078', 1), at(540, 485, 90, 16, '8a1a50', .9), at(860, 497, 140, 26, 'a50f72', 1), at(1040, 500, 80, 28, 'c8148a', 1), at(800, 528, 95, 16, 'e01890', 1), at(1000, 470, 110, 16, '5a2a6a', .85), at(945, 515, 40, 22, 'f045a8', .9),
        at(790, 462, 48, 30, 'f0a06a', .95), at(815, 485, 60, 12, 'ffc08a', .9), at(550, 590, 120, 38, 'e6a6d4', .9), at(610, 620, 60, 40, 'f3c2e2', .9), at(430, 625, 70, 40, 'd9a0c8', .8), at(330, 650, 42, 34, '3a2030', .85), at(450, 668, 36, 24, '4a2440', .85), at(400, 610, 26, 34, '8a5a6a', .7),
        at(190, 640, 44, 28, 'f5a070', .75), at(300, 640, 70, 60, 'ffe27a', .35), at(545, 692, 60, 28, 'ffc08a', .8), at(570, 705, 50, 16, 'ffe27a', .9), at(640, 765, 60, 30, '8a1a50', .85), at(735, 735, 60, 42, 'a81860', .9), at(860, 715, 95, 24, '5a2038', .9), at(850, 767, 80, 14, 'd08a50', .85), at(1000, 735, 60, 26, 'dfe4a0', .8), at(1110, 697, 50, 14, '8a5050', .7), at(1190, 742, 52, 28, 'c9c08a', .7),
        at(890, 560, 160, 14, '4a3050', .7), at(1010, 560, 100, 18, '5a2a6a', .8), at(1120, 575, 34, 26, '4a3050', .75), at(1205, 575, 62, 18, 'e860b0', .9), at(1270, 590, 60, 32, '9a50e0', .75), at(1300, 640, 95, 34, '6038d8', .85), at(1250, 690, 85, 16, '8a60e8', .8), at(1160, 640, 60, 30, '8a90e0', .7), at(1330, 520, 90, 20, 'd9a0c8', .7), at(1380, 600, 90, 22, 'b99aa6', .6), at(1440, 650, 80, 26, '9a50e0', .45), at(1420, 480, 70, 16, 'e6a6d4', .5)], 4.6)
    # white-hot streaks, small dark blocks and combs of ticks
    for x, y, a, h, k in ((1030, 640, 125, 30, 1), (870, 622, 130, 22, .95), (1010, 598, 120, 14, .9), (640, 690, 60, 34, .8), (330, 600, 170, 9, .85), (560, 545, 170, 8, .8), (850, 545, 150, 7, .85), (880, 380, 150, 16, .75), (250, 420, 170, 12, .7), (850, 690, 170, 8, .8)): x_, y_, a_, h_, *_ = at(x, y, a, h, '', 1); o.append(glow('ffffff', x_, y_, a_, h_, k))
    for _ in range(70): x, y = min(1700, max(330, R.gauss(960, 330))), U(300, 780); w = U(12, 60); o.append(rect(x, y, w, U(8, 34), R.choice(['#2a0f30', '#35123c', '#43143c', '#7a1048', '#ffffff', '#f4ecff']), U(.25, .7)))
    for _ in range(26): x, y = min(1600, max(480, R.gauss(960, 300))), U(280, 800); c = R.choice(['#fff', '#fff', '#2a0f30']); o += [rect(x + i*7, y, 3, U(10, 24), c, .8) for i in range(R.randint(5, 13))]
    # fine buses
    for x0, x1, y0, y1, n, sg0 in ((340, 1080, 150, 300, 20, 1), (560, 1150, 180, 260, 7, -1), (330, 760, 380, 640, 9, 1), (440, 960, 640, 860, 18, -1), (1000, 1600, 660, 820, 12, 1), (1050, 1560, 330, 480, 9, -1), (1250, 1700, 520, 700, 6, 1), (900, 1500, 480, 660, 6, 1)):
        for _ in range(n):
            k = R.randint(2, 6); st = U(8, 11); o.append(bus(R, U(x0, x1-120), U(y0, y1), k, st, [U(20, 110), U(12, 52), U(14, 90), U(10, 36), U(20, 120)][:R.choice([3, 5, 5])], sg0 if R.random() < .7 else -sg0, U(2.2, 3.), R.choices(['#ffffff', '#f3e8ff', '#dbe6ff', '#c9a6ff', '#f59ad0'], [6, 2, 2, 1.5, 1])[0], U(.55, .9)))
    # bold traces, followed one by one from the photo
    T = [[(345, 190), (380, 225), (480, 225), (560, 300)], [(440, 190), (500, 252), (620, 252)], [(480, 180), (570, 180), (600, 210), (700, 210), (745, 165)], [(520, 200), (560, 240), (690, 240), (750, 190), (775, 160)], [(380, 260), (440, 260), (520, 340), (560, 340)], [(690, 290), (730, 290), (755, 265), (850, 265)], [(630, 345), (690, 290), (805, 290), (835, 320), (835, 380)],
         [(480, 370), (535, 370), (580, 410), (690, 402), (740, 362), (870, 352), (950, 345)], [(510, 400), (560, 438), (700, 432), (760, 385), (950, 378)], [(330, 440), (500, 432), (500, 465)], [(600, 470), (705, 462), (705, 488), (890, 470), (900, 495), (948, 495)], [(850, 345), (850, 400), (875, 418)], [(815, 300), (815, 350)],
         [(1000, 355), (1075, 270), (1130, 235), (1200, 230)], [(1070, 340), (1130, 390), (1300, 388)], [(1060, 320), (1090, 355), (1170, 345), (1250, 345)], [(1110, 400), (1150, 410), (1370, 408)], [(1000, 478), (1085, 462), (1285, 455), (1285, 440), (1100, 448)], [(1000, 500), (1085, 497), (1085, 465)], [(1165, 520), (1290, 512), (1300, 500), (1510, 490), (1660, 480)], [(1180, 530), (1300, 524), (1520, 500)],
         [(160, 640), (215, 575), (270, 560), (420, 552), (440, 572), (560, 562)], [(215, 575), (215, 625)], [(262, 570), (262, 640)], [(262, 580), (300, 612), (300, 628)], [(335, 612), (430, 604), (560, 606), (700, 600)], [(335, 612), (335, 655)], [(335, 658), (560, 660), (740, 655), (950, 652)], [(735, 690), (735, 632), (830, 625)], [(1000, 640), (1200, 625), (1400, 612)],
         [(765, 730), (765, 760), (800, 790), (800, 820)], [(790, 715), (790, 750), (825, 780), (825, 826)], [(830, 700), (850, 730), (850, 800)], [(900, 690), (930, 720), (930, 760), (870, 820)], [(640, 690), (700, 750), (760, 830), (900, 838), (960, 890), (1010, 890)], [(700, 860), (905, 858), (940, 885)],
         [(1000, 745), (1110, 740), (1110, 718), (1360, 706), (1520, 700)], [(1000, 720), (1200, 712), (1300, 690), (1520, 688), (1540, 668), (1650, 660)], [(1180, 830), (1250, 800), (1290, 835), (1440, 842), (1490, 880)], [(1520, 700), (1660, 690), (1725, 750), (1725, 800)], [(1590, 700), (1690, 780), (1690, 830)], [(1540, 850), (1600, 800), (1680, 760)],
         [(1680, 558), (1880, 548)], [(1690, 592), (1870, 578)], [(1690, 640), (1880, 630)], [(1700, 690), (1890, 672), (1890, 695), (1700, 710)], [(1840, 780), (1900, 760), (1960, 705)], [(600, 10), (600, 40), (665, 36), (665, -10)], [(1050, 860), (1050, 892)]]
    for p in T: o.append(pl(p, U(4., 5.4), '#fff', .95))
    for x, y in [(1055, 292), (1310, 388), (1380, 408), (572, 562), (302, 634), (215, 636), (812, 284), (585, 412), (870, 420), (808, 505), (1065, 858), (300, 595)]: o.append(node(x, y, 9))
    for i in range(6): o.append(pl([(1392 + i*24, 462 - i*2), (1492 + i*24, 345 - i*2)], 7 if i % 2 else 5, ['#fff', '#fff', '#fff6d8'][i % 3]))
    for i in range(4): o += [pl([(1712 + i*34, 462), (1762 + i*30, 400)], 4.4), node(1706 + i*34, 472, 7)]
    # prism arcs and glints: thin, brightest in the middle
    for P, w, q in (((430, 640, 560, 830, 800, 970), 4.6, .8), ((620, 670, 720, 800, 880, 930), 3.6, .75), ((1000, 130, 1070, 120, 1080, 80), 3, .6), ((1040, 160, 1130, 150, 1150, 85), 3.6, .6)):
        for j, c in enumerate(('#e8503a', '#ff8a3a', '#ffb84a', '#f8ec8a', '#c4ecd0')):
            d = f'M{P[0]+j*w:.1f} {P[1]-j*w*.5:.1f}Q{P[2]+j*w:.1f} {P[3]-j*w*.5:.1f} {P[4]+j*w:.1f} {P[5]-j*w*.5:.1f}'
            for f0, f1, k in ((0, 1, .28), (.12, .88, .3), (.25, .72, .42)): o.append(f'<path d="{d}" pathLength="1" stroke-dasharray="0 {f0} {f1-f0:.2f} 2" fill="none" stroke="{c}" stroke-width="{w*1.2:.1f}" opacity="{q*k:.2f}"/>')
    for i, (x, y, w) in enumerate([(1088, 792, 170), (1100, 806, 150), (1095, 778, 120), (745, 676, 180), (735, 664, 150)]): o.append(rect(x, y, w, 6, '#fff3c0', .95))
    # long light streaks
    for _ in range(46):
        x, y = U(250, 1500), R.choice([U(405, 520), U(540, 680), U(690, 760)]); w = U(120, 460); o.append(glow('white', x + w/2, y, w/2, U(1.6, 4), U(.6, 1)))
    return ''.join(o)


# white area of the cover in this frame (ridge, tail, lower edge), so that the art never spills on the carbon deck or fin
CLIP = [(-150, -40), (560, -40), (700, 10), (1000, 30), (1400, 125), (1800, 270), (2000, 330), (2000, 745), (1880, 765), (1700, 800), (1640, 850), (1700, 905), (1500, 965), (1000, 985), (700, 960), (300, 900), (0, 845), (-150, 830)]
def panel(w, h, seed, axis=.5, density=1., flare=True, tone='pod'):
    """The same style for any other panel, w x h mm. Fades out towards the edges. tone: 'pod' (magenta and amber), 'wing' (plum, navy and brown, for the stars), 'pale'."""
    R = random.Random(seed); U = R.uniform; W_, H_ = w/MM, h/MM; ay = H_*axis; area = W_*H_/2.0e6*density*2.2; env = lambda x, y: max(0, 1-abs(x/W_-.5)**2.4*5)*max(0, 1-(abs(y-ay)/(H_*.56))**2)
    L = {'pod': (['b00d6a', 'c01078', 'c8148a', 'e01890', '2c1440', '33103c', 'e6a6d4', 'f3c2e2', '9a50e0', '6038d8', 'f0a06a', 'd08a50', '8a1a50', '8c4a5c'], .85), 'wing': (['2c1440', '33103c', '1f1838', '2a3a86', '5a2a6a', '3a2030', '8c4a5c', '9a6a74', 'c8148a', '6038d8', 'd08a50', 'e6a6d4'], .8), 'pale': (['d9a0c8', 'e6a6d4', 'f3c2e2', '9a6a74', 'c01078', '6038d8', 'f0a06a', '8a5a6a', '33103c'], .55)}[tone]
    C = [(W_*.5, ay, W_*.46, H_*.5, 'c3cfdb', .75), (W_*.42, ay-H_*.2, W_*.4, H_*.24, 'cdd8e4', .6)]
    for i in range(int(16 + 10*density)): x, y = W_*(.14 + .72*(i+.5)/(16 + 10*density)) + R.gauss(0, W_*.05), ay + H_*R.gauss(0, .13); C.append((x, y, W_*U(.05, .13), H_*U(.05, .12), R.choice(L[0]), max(.15, env(x, y))*L[1]*U(.75, 1.1)))
    C += [(W_*.14, ay+H_*.06, W_*.08, H_*.13, 'f5a070', .6), (W_*.64, ay+H_*.17, W_*.1, H_*.07, 'ffe27a', .7)]; o = light(R, C, 3.); o += [glow('ffffff', W_*.5, ay+H_*.05, W_*.42, H_*.05, .95), glow('ffffff', W_*.3, ay-H_*.12, W_*.24, H_*.03, .8), glow('ffffff', W_*.7, ay-H_*.05, W_*.2, H_*.03, .8)]
    for _ in range(int(34*area)):
        x, y = W_*U(.1, .85), ay + H_*R.gauss(0, .13); e = env(x, y)
        if e > .2: o.append(rect(x, y, U(12, 60), U(8, 30), R.choice(['#2a0f30', '#43143c', '#7a1048', '#ffffff', '#f4ecff']), e*U(.3, .75)))
    for _ in range(int(80*area)):
        x, y = W_*U(.03, .85), ay + H_*R.gauss(0, .24); e = env(x+60, y)
        if e > .12 and 0 < y < H_: o.append(bus(R, x, y, R.randint(2, 6), U(8, 11), [U(20, 110), U(12, 50), U(14, 90), U(10, 36), U(20, 110)][:R.choice([3, 5])], R.choice([1, -1]), U(2.4, 3.4), R.choices(['#ffffff', '#efe2ff', '#dbe6ff', '#a884e8'], [7, 2, 2, 1.2])[0], min(1, e*1.3)))
    for _ in range(int(22*area)):
        x, y = W_*U(.1, .75), ay + H_*R.gauss(0, .2); a, d, g_ = U(60, 200), U(16, 60), R.choice([1, -1]); o += [pl([(x, y), (x+a, y), (x+a+d, y+g_*d), (x+a+d+U(60, 220), y+g_*d)], U(4., 5.6), '#fff', min(1, env(x+a, y)*1.6))]
        if R.random() < .5: o.append(node(round(x-8), round(y), 8))
    if flare:
        for X0, w_ in ((.12, 5), (.24, 4)):
            for j, c in enumerate(('#e8503a', '#ff8a3a', '#ffb84a', '#f8ec8a')): o.append(f'<path d="M{W_*X0+j*w_:.1f} {ay-H_*.02:.1f}Q{W_*(X0+.05)+j*w_:.1f} {ay+H_*.25:.1f} {W_*(X0+.17)+j*w_:.1f} {ay+H_*.42:.1f}" fill="none" stroke="{c}" stroke-width="{w_*1.2}" opacity=".45"/>')
    return f'<g transform="scale({MM})">' + ''.join(o) + '</g>'


def scene(seed, clouds, buses, n=3.6, bold=0, white=()):
    """The same style laid out cloud by cloud: (x, y, rx, ry, colour, strength) in mm. white: hot streaks (x, y, rx, ry)."""
    R = random.Random(seed); U = R.uniform; C = [(x/MM, y/MM, rx/MM, ry/MM, c, k) for x, y, rx, ry, c, k in clouds]; o = light(R, C, n); hot = [c for c in C if c[4] not in ('c3cfdb', 'cdd8e4', '8a90e0', 'dfe4a0')]
    o += [glow('ffffff', x/MM, y/MM, a/MM, b/MM, .95) for x, y, a, b in white]
    for _ in range(buses//2): x, y, a, b, c, k = R.choice(hot); o.append(rect(x + R.gauss(0, a*.6), y + R.gauss(0, b*.6), U(10, 50), U(8, 26), R.choice(['#2a0f30', '#43143c', '#7a1048', '#ffffff', '#f4ecff']), U(.25, .7)*k))
    for _ in range(buses): x, y, a, b, c, k = R.choice(hot); o.append(bus(R, x + R.gauss(-a*.3, a*.7), y + R.gauss(0, b*.8), R.randint(2, 5), U(8, 11), [U(20, 100), U(10, 40), U(14, 80), U(10, 30), U(20, 100)][:R.choice([3, 5])], R.choice([1, -1]), U(2.3, 3.2), R.choices(['#ffffff', '#efe2ff', '#dbe6ff', '#f59ad0'], [7, 2, 2, 1])[0], U(.55, .95)))
    for _ in range(bold):
        x, y, a, b, c, k = R.choice(hot); x += R.gauss(-a*.4, a*.6); y += R.gauss(0, b*.8); l, d, g_ = U(60, 180), U(14, 46), R.choice([1, -1]); o.append(pl([(x, y), (x+l, y), (x+l+d, y+g_*d), (x+l+d+U(60, 200), y+g_*d)], U(3.8, 5.2), '#fff', .95))
        if R.random() < .5: o.append(node(round(x-8), round(y), 8))
    return f'<g transform="scale({MM})">' + ''.join(o) + '</g>'


def on_skin(x, y, z): return (x-2000)/MM, 1073 + 1.192*(y-z)                    # a point of the car (design mm, before the ride-height lift) in this frame
VB = (-700, -60, 2700, 1080)                                                   # one decal per side, wide enough for the marks ahead of the graphic
SEAM = [on_skin(*q) for q in ((1985, 126, 768), (2094, 110, 768), (2340, 111, 766), (2594, 106, 753), (2680, 105, 745), (2868, 90, 714), (3055, 94, 679), (3148, 85, 655), (3250, 66, 628), (3363, 54, 600))]
def svg(right, marks):
    """marks: function drawing the lettering; graphics are mirrored on the right, lettering is not."""
    mx = lambda s: f'<g transform="matrix(-1 0 0 1 {2*VB[0]+VB[2]} 0)">{s}</g>' if right else s
    thin = pl(SEAM, 2.2, '#5b606b', .9) + pl([(1000, 905), (1000, 1010)], 2.2, '#5b606b', .9) + pl([(975, 345), (978, 300)], 2, '#5b606b', .8) + pl([(-30, -40), (-10, 90), (60, 215), (135, 290)], 2, '#8b909c', .9)
    bolts = ''.join(f'<circle cx="{x}" cy="{y}" r="5" fill="#2b2d33"/>' for x, y in ((70, 208), (145, 303), (153, 337), (62, 497), (1013, 657), (1022, 890), (1805, 365)))
    ring = '<ellipse cx="86" cy="333" rx="36" ry="22" fill="none" stroke="#2a1216" stroke-width="5"/>' + rect(62, 302, 36, 13, '#c8152a')
    clip = f'<clipPath id="cv"><polygon points="{" ".join(f"{x},{y}" for x, y in CLIP)}"/></clipPath>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(map(str, VB))}"><title>Engine cover, {"right" if right else "left"}: circuit graphic, panel seams and marks, seen at 45 degrees from the side and above</title><defs>{clip}{DEFS}</defs>' + mx(f'<g clip-path="url(#cv)">{cover()}</g>{thin}{bolts}{ring}') + marks(right, mx) + '</svg>'
