#!/usr/bin/env python3
"""Draws helmet_5.svg (Bortoleto) and helmet_27.svg (Hulkenberg). uv run --with fonttools python blender/cars/audi/livery/helmets.py
Shapes were read off three straight views (left, front, right; 700 px frames) and projected onto a sphere, so each point below is a photo pixel.
The crowns come from the T-camera pictures of the race (lap 27 and lap 1), ray by ray onto the shell: crown points are shares of the radius from above.
Output: svg x = azimuth in degrees (0 = visor centre, + = driver's left), svg y = -elevation."""
import math
from gen import at, mark, text, warp, path, save, M, BPG
NAVY, HWHITE, HGREY, HRED = '#131828', '#f1f3f3', '#8a8e92', '#e2231a'
GRN, YELW, DKG = '#2f8f2c', '#f5c70c', '#0c7a4a'
clampi = lambda v: max(-1, min(1, v))


class View:
    """Straight photo of a helmet. c = centre px, r = (half depth or width, half height) px, kind L, F or R."""
    def __init__(s, kind, c, r): s.k, s.c, s.r = kind, c, r
    def __call__(s, x, y):
        a, z = (x-s.c[0])/s.r[0], clampi((s.c[1]-y)/s.r[1]); el = math.asin(z); ce = max(math.cos(el), .05)
        az = math.degrees(math.asin(clampi(a/ce))) if s.k == 'F' else math.degrees(math.acos(clampi(-a/ce))) if s.k == 'L' else -math.degrees(math.acos(clampi(a/ce)))
        return az, -math.degrees(el)
    def line(s, p, close=True):
        q = []; pts = list(p) + ([p[0]] if close else [])
        for a, b in zip(pts, pts[1:]):
            n = max(1, int(math.dist(a, b)//8)); q += [(a[0]+(b[0]-a[0])*j/n, a[1]+(b[1]-a[1])*j/n) for j in range(n)]
        if not close: q.append(pts[-1])
        return ' '.join('%.2f,%.2f' % s(*u) for u in q)
    def poly(s, p, fill, stroke=None, w=1): return f'<polygon points="{s.line(p)}" fill="{fill}"' + (f' stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round"' if stroke else '') + '/>'
    def curve(s, p, stroke, w): return f'<polyline points="{s.line(p, False)}" fill="none" stroke="{stroke}" stroke-width="{w}"/>'
    def put(s, n, x0, y0, x1, y1, fill, dy=0, extra=''):                       # box in photo pixels; dy = rise of the right end (px)
        return path(warp(n, lambda u, v: s(x0+(x1-x0)*u, y0+(y1-y0)*v - dy*u)), '', fill, extra)
    def quad(s, n, TL, TR, BL, fill, extra=''): return path(warp(n, lambda u, v: s(TL[0]+(TR[0]-TL[0])*u+(BL[0]-TL[0])*v, TL[1]+(TR[1]-TL[1])*u+(BL[1]-TL[1])*v)), '', fill, extra)


def chin(n, az, dn, w, c):                                                     # upright mark at an azimuth, dn degrees below the visor line, w degrees wide
    m = M[n] if isinstance(n, str) else n; k = math.cos(math.radians(dn)); h = w*k*m['h']/m['w']; return mark(m, (az-w/2, dn-h/2), (az+w/2, dn-h/2), (az-w/2, dn+h/2), c)
def star(cx, cy, r, a=0, k=.42): return [(cx+(r if i % 2 == 0 else r*k)*math.sin(math.radians(a+i*36)), cy-(r if i % 2 == 0 else r*k)*math.cos(math.radians(a+i*36))) for i in range(10)]
def above(f, fill, step=2):                                                    # everything above elevation f(azimuth)
    az = [-180+step*i for i in range(360//step+1)]; return f'<polygon points="-180,-90 {" ".join(f"{a},{-f(a):.2f}" for a in az)} 180,-90" fill="{fill}"/>'
def stripe(d, lo_f, lo_r):                                                     # lower edge of the centre stripe: half width .54 at the visor, .475 over the crown and at the back
    def f(a):
        c = math.cos(math.radians(a)); w = (.475 + .065*c**1.5 if c > 0 else .475) + d; s = abs(math.sin(math.radians(a))); lo = lo_f if c > 0 else lo_r; return max(lo, math.degrees(math.acos(w/s))) if s > w else lo
    return f
def crown(p, fill, extra=''):                                                  # polygon near the pole, given as (rearward, left) shares of the radius seen from above
    q = []
    for a, b in zip(p, p[1:]+p[:1]):
        n = max(1, int(math.dist(a, b)//.03)); q += [(a[0]+(b[0]-a[0])*j/n, a[1]+(b[1]-a[1])*j/n) for j in range(n)]
    P = []; last = None
    for x, y in q:
        az = math.degrees(math.atan2(y, -x))
        if last is not None:
            while az-last > 180: az -= 360
            while az-last < -180: az += 360
        last = az; P.append((az, -math.degrees(math.acos(min(1, math.hypot(x, y))))))
    wrap = abs(P[-1][0]-P[0][0]) > 180                                         # the outline goes around the pole: close it along the pole line
    pts = ' '.join(f'{a:.2f},{e:.2f}' for a, e in (P + [(P[-1][0], -90), (P[0][0], -90)] if wrap else P)); return ''.join(f'<polygon transform="translate({k} 0)" points="{pts}" fill="{fill}" {extra}/>' for k in (-360, 0, 360))


def castrol(v, x0, y0, x1, y1, dy, red): i = .2; m = x0+(x1-x0)*i; return [v.put('castrol_icon', x0, y0, m, y1, '#0f8a47', dy*i), v.put('castrol_text', x0+(x1-x0)*.225, y0-dy*.225, x1, y1-dy*.225, red, dy*.775)]
def paulaner(v, cx, cy, rx, ry, rim):
    return [v.poly([(cx+rx*math.cos(t/9*math.pi), cy+ry*math.sin(t/9*math.pi)) for t in range(18)], rim), v.poly([(cx+rx*.7*math.cos(t/9*math.pi), cy+ry*.7*math.sin(t/9*math.pi)) for t in range(18)], '#d3392c'),
            v.poly([(cx+rx*.42*math.cos(t/9*math.pi), cy+ry*.55*math.sin(t/9*math.pi)) for t in range(18)], '#e8c9a4'), v.put('paulaner', cx-rx, cy-ry, cx+rx, cy+ry, '#f4efe2')]


# ================================================================ Hulkenberg, 27: white, grey centre stripe, red outlined name and number
def hul():
    Lv, F, Rv = View('L', (350, 365), (305, 285)), View('F', (337, 362), (250, 285)), View('R', (345, 372), (305, 285)); o = [f'<rect x="-180" y="-90" width="360" height="150" fill="{HWHITE}"/>']
    o += [above(stripe(.030, 29, -4), HRED), above(stripe(.019, 29, -4), '#17181b'), above(stripe(0, 29, -4), HGREY)]
    o += [crown([(-.72, s*.045), (-.72, s*.215), (-.30, s*.23), (.10, s*.23), (.52, s*.22), (.52, s*.038), (.10, s*.036), (-.30, s*.038)], HRED) for s in (1, -1)]
    t27 = text('27', 'av_it'); o += [''.join(at(t27, k, -46, h=17, w=43, fill=c, extra=f'stroke="{c}" stroke-width="{q}"') for k in (-180, 180)) for c, q in ((HRED, 2.6), ('#fbfbfb', .2))]
    # rear band
    for s in (1, -1): o.append(f'<polygon points="{s*150},-14 {s*146},20 {s*150},60 {s*180},60 {s*180},-14" fill="{HGREY}"/><polyline points="{s*150},-14 {s*146},20 {s*150},60" fill="none" stroke="{HRED}" stroke-width="2.4"/><polyline points="{s*148.6},-14 {s*144.6},20 {s*148.6},60" fill="none" stroke="#17181b" stroke-width="1.4"/>')
    # forehead
    o += [F.put('revolut', 232, 158, 441, 200, '#23262c'), F.poly([(268, 128), (322, 120), (320, 134), (266, 142)], HRED), F.poly([(352, 120), (408, 126), (406, 140), (352, 134)], HRED), *paulaner(F, 337, 90, 62, 30, '#2a3050')]
    # visor strip: white with four rings, three visible
    for v, x, y, w, d in ((F, 337, 235, 112, 0), (Lv, 153, 281, 76, -24), (Rv, 560, 281, 76, 24)): o.append(v.put('audi', x-w/2, y-18+d*.5, x+w/2, y+18+d*.5, '#15171a', d))
    # chin: red V, grey vents, marks
    o += [F.poly([(205, 408), (468, 408), (484, 418), (468, 462), (338, 508), (205, 462), (190, 418)], '#1a1a1c'), F.poly([(212, 404), (464, 404), (476, 416), (462, 456), (338, 500), (212, 456), (198, 416)], HRED)]
    for s in (1, -1): X = lambda d: 337+s*d; o += [F.poly([(X(76), 408), (X(130), 412), (X(118), 446), (X(72), 456)], '#1a1a1c'), F.poly([(X(80), 412), (X(124), 416), (X(114), 442), (X(76), 450)], '#8d9196'), F.poly([(X(70), 505), (X(110), 512), (X(92), 486)], '#6d7276')]
    o += [F.poly([(312, 408), (362, 408), (350, 470), (324, 470)], '#b8bcc0'), chin('adidas', 0, 32, 12, '#141414'), chin('audi', 0, 43, 32, '#141414')]
    for v, s, x in ((Lv, 1, lambda q: q), (Rv, -1, lambda q: 700-q)):          # marks that both sides share
        L_ = s > 0; b = lambda n, x0, y0, x1, y1, c, dy: v.put(n, *((x0, y0, x1, y1) if L_ else (x(x1), y0, x(x0), y1)), c, dy if L_ else -dy)
        o += [v.poly([(x(q), y) for q, y in ((495, 265), (640, 262), (636, 345), (560, 340), (565, 318))], HGREY, '#1b1c1f', 1.1), v.poly([(x(q), y) for q, y in ((560, 440), (610, 400), (600, 560), (540, 560))], HGREY)]
        if L_:                                                                # 27 in white with a red outline
            two = [(285, 372), (468, 354), (494, 356), (497, 378), (490, 404), (468, 412), (420, 416), (418, 428), (482, 420), (470, 452), (440, 468), (400, 474), (318, 478), (292, 490), (284, 526), (234, 520), (240, 480), (262, 462), (300, 455), (420, 446), (440, 440), (446, 424), (280, 420)]
            o += [v.poly(two, '#fbfbfb', HRED, 1.0), v.poly([(505, 353), (642, 329), (636, 372), (606, 398), (545, 482), (462, 556), (432, 550), (505, 484), (572, 404), (503, 398)], '#fbfbfb', HRED, 1.0)]
        else:                                                                  # the name runs down towards the chin
            t = text('HULKENBERG', 'av_it', -30); o.append(v.quad(t, (20, 258), (588, 452), (-10, 372), '#fbfbfb', f'stroke="{HRED}" stroke-width="1.1"'))
        o += [f'<polygon points="{" ".join(f"{q:.1f},{r:.1f}" for q, r in star(s*47, 21, 9.5, 8))}" fill="#c3c7ca" stroke="#2b2d30" stroke-width=".7"/>', b('nexo', 260, 118, 476, 160, '#202226', 0), b('perk', 190, 185, 306, 252, '#202226', 12), b('piqadro', 390, 208, 550, 256, '#3a3d42', 4), *(castrol(v, 358, 324, 520, 356, 8, HRED) if L_ else castrol(v, 183, 322, 352, 358, -8, HRED)),
              b('revolut', 243, 412, 415, 450, '#15171a', 8), chin('visitqatar', s*34, 34, 19, '#15171a'), chin('camozzi', s*63, 34, 19, '#15171a')]
        cx = 322 if L_ else 280; o += [v.poly([(cx+22*math.cos(t/9*math.pi), 534+22*math.sin(t/9*math.pi)) for t in range(18)], '#15171a'), v.curve([(cx-10, 534), (cx-2, 543), (cx+11, 526)], '#ffffff', 1.4), v.put(text('Admin', 'av'), cx+28, 512, cx+112, 532, '#15171a', 2), v.put(text('By Request', 'av'), cx+28, 536, cx+125, 554, '#15171a', 2)]
        o += [v.curve([(x(q), y) for q, y in ((345, 186), (420, 190), (500, 212), (590, 222))], '#5b5f64', .5), v.curve([(x(q), y) for q, y in ((430, 105), (470, 150), (500, 178), (505, 135), (560, 125))], '#4a4d52', .5)]
    o.append('<path d="' + 'M-180 43L-120 41L-70 46L0 58L70 46L120 41L180 43L180 60L-180 60Z" fill="#17181b"/>' + '<path d="M-180 45L-120 43L-70 48L0 60L70 48L120 43L180 45L180 60L-180 60Z" fill="#7f8488"/>'); save('helmet_27', o)


# ================================================================ Bortoleto, 5: Brazilian bands of navy, green, yellow and white
def bor():
    Lv, F, Rv = View('L', (355, 385), (330, 285)), View('F', (345, 380), (258, 295)), View('R', (345, 380), (330, 285)); o = [f'<rect x="-180" y="-90" width="360" height="150" fill="{NAVY}"/>']
    o.append(above(lambda a: 32.5 + 5.5*math.cos(math.radians(a)), GRN)); o.append(above(lambda a: 34 + 5.5*math.cos(math.radians(a)), HWHITE))
    # crown, seen from above: one round cap (elevation 50.5). Yellow in front, green behind an arc with the flag, white all around
    R_ = .637; ring = lambda a0, a1, n=30: [(-R_*math.cos(math.radians(a0+(a1-a0)*t/n)), R_*math.sin(math.radians(a0+(a1-a0)*t/n))) for t in range(n+1)]
    arc = [(.21, -.57), (.29, -.47), (.33, -.36), (.352, -.25), (.367, -.12), (.372, 0), (.367, .12), (.352, .25), (.33, .36), (.29, .47), (.21, .57)]
    o += [above(lambda a: 50.5, YELW), crown(ring(109, 251) + arc, '#35c21e')]
    for s in (1, -1):                                                          # golden wing on each side: dark feathers from the root in front towards the rim and back
        for j, (tx, ty) in enumerate(((-.27, .34), (-.27, .42), (-.25, .50), (-.21, .565), (-.15, .605), (-.08, .625), (0, .625), (.07, .61), (.125, .57), (.15, .50))):
            r = (-.215 + .012*j, .14 + .022*j); m = ((r[0]+tx)/2 - .03 + .004*j, (r[1]+ty)/2 + .035); q = [((1-t)**2*r[0]+2*t*(1-t)*m[0]+t*t*tx, (1-t)**2*r[1]+2*t*(1-t)*m[1]+t*t*ty) for t in [i/8 for i in range(9)]]; w = [.0135*math.sin(math.pi*(.16+.84*i/8))**.7 for i in range(9)]
            nrm = lambda i: (lambda dx, dy: (dy/math.hypot(dx, dy), -dx/math.hypot(dx, dy)))(q[min(i+1, 8)][0]-q[max(i-1, 0)][0], q[min(i+1, 8)][1]-q[max(i-1, 0)][1]); L = [(q[i][0]+nrm(i)[0]*w[i], s*(q[i][1]+nrm(i)[1]*w[i])) for i in range(9)]; K = [(q[i][0]-nrm(i)[0]*w[i], s*(q[i][1]-nrm(i)[1]*w[i])) for i in range(9)]
            o.append(crown([(x*1.0-.006, y) for x, y in L] + [(x+.012, y) for x, y in K[::-1]], '#c9920f')); o.append(crown(L + K[::-1], '#6b4a16'))
    disc = lambda cx, cy, rx, ry, n=28: [(cx+rx*math.cos(t/n*2*math.pi), cy+ry*math.sin(t/n*2*math.pi)) for t in range(n)]
    o += [crown([(.392, 0), (.50, .235), (.608, 0), (.50, -.235)], '#f2e21b'), crown(disc(.503, 0, .072, .088), '#2030b8'), crown([(.478+.03*(y/.085)**2 - .012 + k, y) for k, ys in ((0, range(-8, 9)), (.014, range(8, -9, -1))) for y in [v*.0104 for v in ys]], '#e8eef8')]
    o += [crown(disc(.503+x, y, .0032, .0040, 8), '#dfe6ff') for x, y in ((.02, -.05), (.03, -.02), (.024, .012), (.036, .03), (.02, .045), (.045, -.005), (.05, .022), (.012, -.01), (.04, -.038))]
    # back of the shell
    wr = lambda p, c, st=None, w=1: ''.join(f'<polygon transform="translate({k} 0)" points="{" ".join(f"{x},{y}" for x, y in p)}" fill="{c}"' + (f' stroke="{st}" stroke-width="{w}"' if st else '') + '/>' for k in (-360, 0))
    o += [wr([(138, -9), (222, -9), (236, 15), (124, 15)], YELW, GRN, 1), wr([(118, 21), (242, 21), (250, 34), (110, 34)], HWHITE), wr([(128, 34), (232, 34), (236, 52), (124, 52)], YELW, GRN, 1)]
    five = text('5', 'avb'); o += [''.join(at(five, k, -41.5, h=14.5, w=23, fill='#35c21e', slant=.12) for k in (-180, 180)), ''.join(f'<rect x="{k-10}" y="-27" width="20" height="15" rx="2" fill="#2446a0" stroke="#dfe4ea" stroke-width=".7"/>' + at(five, k, -19.5, h=11, w=11, fill='#cdd8d0') for k in (-180, 180))]
    # forehead panel
    o += [F.poly([(205, 193), (475, 193), (452, 262), (420, 268), (260, 268), (228, 262)], '#cfd3d6'), F.poly([(212, 196), (468, 196), (446, 262), (420, 266), (260, 266), (234, 262)], GRN), F.put('revolut', 238, 203, 448, 252, '#ffffff'), *paulaner(F, 343, 137, 70, 40, '#24306b')]
    o += [F.poly([(100, 292), (180, 272), (345, 266), (505, 272), (590, 292), (590, 322), (505, 304), (345, 300), (180, 304), (100, 322)], HWHITE)]
    # chin
    o += [F.poly([(120, 455), (570, 455), (560, 600), (345, 640), (130, 600)], HWHITE), F.poly([(120, 420), (570, 420), (570, 452), (520, 466), (345, 474), (170, 466), (120, 452)], '#16181d'), F.poly([(318, 455), (345, 438), (372, 455), (345, 472)], '#cfc27a'), F.put('audi', 288, 270, 390, 300, '#15171a')]
    for v, s in ((Lv, 1), (Rv, -1)):
        L_ = s > 0; x = (lambda q: q) if L_ else (lambda q: 700-q); P = lambda p, c, st=None, w=1: v.poly([(x(q), y) for q, y in p], c, st, w); b = lambda n, x0, y0, x1, y1, c, dy: v.put(n, *((x0, y0, x1, y1) if L_ else (x(x1), y0, x(x0), y1)), c, dy if L_ else -dy)
        o += [P([(92, 285), (290, 345), (286, 380), (78, 322)], HWHITE), b('audi', 160, 322, 248, 356, '#15171a', -20),
              P([(415, 270), (655, 258), (628, 312), (600, 322), (385, 350), (382, 320)], '#d9dcde'), P([(418, 274), (648, 262), (624, 309), (598, 318), (389, 346), (388, 320)], GRN),
              P([(312, 292), (345, 270), (408, 272), (376, 330), (380, 356), (640, 340), (600, 398), (560, 404), (300, 440), (262, 430)], '#d9dcde'), P([(316, 294), (347, 274), (402, 276), (371, 330), (376, 360), (632, 344), (597, 394), (558, 400), (300, 435), (268, 428)], YELW),
              P([(240, 446), (640, 402), (610, 440), (585, 462), (250, 520), (180, 522), (160, 505)], '#d9dcde'), P([(244, 450), (630, 407), (606, 437), (582, 457), (250, 515), (186, 516), (170, 503)], NAVY),
              P([(20, 480), (165, 495), (185, 520), (250, 522), (420, 492), (520, 480), (640, 470), (600, 570), (440, 600), (45, 610)], HWHITE),
              P([(328, 520), (505, 492), (600, 500), (560, 560), (470, 580), (270, 598)], GRN), P([(331, 524), (505, 496), (594, 504), (556, 556), (468, 575), (278, 592)], NAVY)]
        o += [b('nexo', 258, 153, 496, 200, '#1d2026', 0), b('perk', 187, 218, 330, 288, '#ffffff', 8), b('piqadro', 362, 210, 538, 255, '#dfe3e6', 2), *(castrol(v, 415, 370, 578, 408, 14, '#c8102e') if L_ else castrol(v, 195, 366, 358, 404, -12, '#c8102e')),
              b('revolut', 330, 455, 508, 505, '#ffffff', 14), chin('icberlin', s*38, 24.5, 20, '#15171a'), chin('visitqatar', s*34, 36, 19, '#15171a'), chin('camozzi', s*60, 35, 17, '#15171a')]
        cx, cy = x(472), 307; o += [v.poly([(cx+40*math.cos(t/9*math.pi), cy+27*math.sin(t/9*math.pi)) for t in range(18)], '#ffffff'), v.poly([(cx+36*math.cos(t/9*math.pi), cy+23*math.sin(t/9*math.pi)) for t in range(18)], '#d8202f'), v.put(text('KitKat', 'fut'), cx-32, cy-16, cx+32, cy+16, '#ffffff', 4*s)]
        o += [b(text('Porto', 'avd'), 372, 538, 480, 575, '#ffffff', 8), P([(325, 548), (366, 544), (366, 580), (325, 584)], '#ffffff')]
    o.append('<path d="M-180 45L-110 45L-60 47L0 52L60 47L110 45L180 45L180 60L-180 60Z" fill="' + YELW + '"/><path d="M-180 48L-110 48L-60 50L0 55L60 50L110 48L180 48L180 60L-180 60Z" fill="#12151c"/><path d="M-180 50L-110 50L-60 52L0 57L60 52L110 50L180 50L180 60L-180 60Z" fill="' + DKG + '"/>'); o += [chin('adidas', 0, 31, 12, '#141414'), chin('audi', 0, 40, 31, '#141414')]; save('helmet_5', o)


hul(); bor(); print('helmets drawn')
