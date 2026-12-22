#!/usr/bin/env python3
"""Draws the Alpine A526 livery for Las Vegas 2026 into livery/*.svg and livery.json. Run after build.py (needs out/atlas.npz):
  uv run --with numpy --with fonttools python blender/cars/alpine/paint.py
Units: 1 SVG unit = 1 mm of the design frame. Positions were read from Las Vegas photos and stills that were unrolled onto the built surface
(research/cars/alpine/measure/unroll.py); see research/cars/alpine/dossier.md. All marks are drawn here as outlines, nothing is taken from an image file."""
import json, math, os
import numpy as np
from fontTools.ttLib import TTCollection, TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'livery'); ROOT = os.path.join(HERE, '..', '..', '..')
PINK, BLUE, NAVY, WHITE, BLACK, CARB, YEL, TURQ = '#ee76bd', '#0562b4', '#081c66', '#f1f4f5', '#0d0d10', '#16161a', '#f3e51b', '#19bfd0'
A = lambda v: np.asarray(v, float)

# ------------------------------------------------------------------ shapes: contours in a unit box, u right, v down
SYS, SUP = '/System/Library/Fonts/', '/System/Library/Fonts/Supplemental/'
FONTS = {'bold': (SYS+'Avenir Next.ttc', 0), 'demi': (SYS+'Avenir Next.ttc', 2), 'med': (SYS+'Avenir Next.ttc', 5), 'reg': (SYS+'Avenir Next.ttc', 7), 'heavy': (SYS+'Avenir Next.ttc', 8), 'heavyi': (SYS+'Avenir Next.ttc', 9),
         'cheavy': (SYS+'Avenir Next Condensed.ttc', 8), 'cheavyi': (SYS+'Avenir Next Condensed.ttc', 9), 'cdemi': (SYS+'Avenir Next Condensed.ttc', 2), 'serif': (SUP+'Times New Roman.ttf', None), 'serifb': (SUP+'Times New Roman Bold.ttf', None),
         'din': (SUP+'DIN Alternate Bold.ttf', None), 'dinc': (SUP+'DIN Condensed Bold.ttf', None), 'black': (SUP+'Arial Black.ttf', None), 'helb': (SYS+'HelveticaNeue.ttc', 1), 'script': (SUP+'Brush Script.ttf', None), 'round': (SUP+'Arial Rounded Bold.ttf', None)}
_f = {}


def font(k):
    if k not in _f: p, i = FONTS[k]; _f[k] = TTFont(p, lazy=True) if i is None else TTCollection(p, lazy=True).fonts[i]
    return _f[k]


def bez(p, n=7):
    p = [A(q) for q in p]; t = np.linspace(0, 1, n+1)[1:, None]
    if len(p) == 3: return ((1-t)**2*p[0] + 2*t*(1-t)*p[1] + t*t*p[2]).tolist()
    return ((1-t)**3*p[0] + 3*t*(1-t)**2*p[1] + 3*t*t*(1-t)*p[2] + t**3*p[3]).tolist()


def text(s, f='demi', track=0.):
    """Outlines of a word, scaled to a unit box around the ink. Returns (contours, aspect)."""
    F = font(f); gs, cm, hm = F.getGlyphSet(), F.getBestCmap(), F['hmtx']; x, C = 0, []; em = F['head'].unitsPerEm
    for ch in s:
        g = cm.get(ord(ch), '.notdef'); pen = DecomposingRecordingPen(gs); gs[g].draw(pen); c = []
        for op, a in pen.value:
            if op == 'moveTo': c = [list(a[0])]
            elif op == 'lineTo': c.append(list(a[0]))
            elif op == 'curveTo': c += bez([c[-1], *a])
            elif op == 'qCurveTo':
                pts = list(a)
                if pts[-1] is None:                                                     # closed contour without on-curve points
                    pts = pts[:-1]; st = ((A(pts[-1])+A(pts[0]))/2).tolist(); c = [st]; pts = pts + [st]
                for i in range(len(pts)-1): e = pts[i+1] if i == len(pts)-2 else ((A(pts[i])+A(pts[i+1]))/2).tolist(); c += bez([c[-1], pts[i], e], 5)
            if op in ('closePath', 'endPath') and len(c) > 2: C.append(A(c) + [x, 0])
        x += hm[g][0] + track*em
    return unit(C, flip=True)


def unit(C, flip=False):
    P = np.vstack(C); lo, hi = P.min(0), P.max(0); w, h = hi-lo; C = [(A(c)-lo)/[w, h] for c in C]
    return [np.column_stack([c[:, 0], 1-c[:, 1]]) if flip else c for c in C], w/h


def poly(*C): return unit([A(c) for c in C])


def ell(cx, cy, rx, ry=None, n=40, a0=0, a1=360): t = np.radians(np.linspace(a0, a1, n)); return np.column_stack([cx + rx*np.cos(t), cy + (ry or rx)*np.sin(t)])


def rrect(x0, y0, x1, y1, r, n=6):
    P = []
    for cx, cy, a in ((x1-r, y0+r, -90), (x1-r, y1-r, 0), (x0+r, y1-r, 90), (x0+r, y0+r, 180)): P.append(ell(cx, cy, r, r, n, a, a+90))
    return np.vstack(P)


def band(P, w):
    """Outline of a polyline of width w (round enough for logos)."""
    P = A(P); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; n = np.column_stack([-d[:, 1], d[:, 0]]); w = np.broadcast_to(w, len(P))[:, None]/2
    return np.vstack([P + n*w, (P - n*w)[::-1]])


def curve(P, n=12):
    """Smooth line through points (Catmull-Rom, centripetal enough for these spacings)."""
    P = A(P); Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); out = [P[:1]]
    for i in range(1, len(Q)-2):
        a, b, c, d = Q[i-1:i+3]; t = np.linspace(0, 1, n+1)[1:, None]; m0, m1 = [(x-y)*np.linalg.norm(c-b)/max(np.linalg.norm(x-y), 1e-9) for x, y in ((c, a), (d, b))]
        out.append((2*t**3-3*t**2+1)*b + (t**3-2*t**2+t)*m0 + (3*t**2-2*t**3)*c + (t**3-t**2)*m1)
    return np.vstack(out)


G = json.load(open(os.path.join(ROOT, 'research/cars/alpine/measure/glyphs.json')))
traced = lambda k: ([A(c) for c in G[k]['paths']], G[k]['aspect'])
arcpt = lambda cx, cy, rx, ry, a, b, n=10: ell(cx, cy, rx, ry, n, a, b).tolist()
BWT = {'B': [[(62, 62), (400, 62), *arcpt(400, 188, 115, 126, -90, 62, 12), (455, 315), *arcpt(430, 445, 120, 140, -55, 90, 12), (62, 585)], [(238, 188), (300, 188), *arcpt(300, 225, 24, 37, -90, 90, 7), (238, 262)], [(240, 397), (330, 397), *arcpt(330, 436, 30, 39, -90, 90, 7), (240, 475)]],
       'W': [[(505, 62), (700, 62), (787, 287), (838, 62), (990, 62), (1057, 287), (1128, 62), (1308, 62), (1268, 210), (1215, 370), (1155, 585), (990, 585), (922, 325), (868, 585), (695, 585), (625, 370), (560, 200)]],
       'T': [[(1335, 80), (1655, 80), (1655, 225), (1560, 225), (1560, 585), (1380, 585), (1380, 225), (1295, 225)]]}
ALP = [(180, 437), (285, 437), (398, 347), (588, 347), (560, 432), (650, 432), (675, 345), (770, 345), (842, 288), (695, 290), (770, 50), (685, 50), (360, 296), (235, 296), (268, 193), (57, 353), (293, 348)]
D4R = [[(220, 150), (350, 310), (355, 470), (397, 472), (385, 560), (360, 562), (360, 680), (262, 680), (262, 562), (110, 562), (112, 455)], [(245, 295), (262, 470), (202, 470)]]
D3R = [[(420, 262), (420, 180), (440, 130), (480, 95), (540, 80), (600, 90), (650, 125), (672, 180), (682, 260), (670, 320), (640, 355), (680, 400), (700, 460), (700, 518), (605, 570), (605, 480), (590, 430), (515, 410), (515, 325), (560, 310), (582, 270), (582, 215), (562, 182), (532, 178), (512, 205), (512, 262)], [(428, 472), (518, 472), (525, 540), (550, 598), (480, 648), (450, 610), (430, 550)]]
D4L = [[(1040, 85), (1118, 85), (1120, 350), (1160, 350), (1150, 408), (1120, 410), (1118, 490), (1045, 452), (1045, 412), (925, 388), (930, 340)], [(1055, 215), (1055, 350), (1008, 350)]]
D3L = [[(1190, 108), (1262, 125), (1242, 190), (1182, 192)], [(1395, 190), (1375, 235), (1362, 268), (1395, 310), (1402, 400), (1380, 460), (1330, 500), (1260, 500), (1210, 465), (1185, 410), (1185, 345), (1252, 345), (1258, 400), (1280, 435), (1310, 432), (1325, 400), (1322, 330), (1300, 300), (1255, 295), (1255, 230), (1290, 225), (1318, 200), (1330, 165)]]
D0 = lambda x: [rrect(x, 0, x+55, 100, 17), rrect(x+18, 15, x+37, 85, 8)[::-1]]
W4 = lambda x: [A([(22, 0), (43, 0), (43, 58), (52, 58), (52, 75), (43, 75), (43, 100), (25, 100), (25, 75), (0, 75), (0, 58)]) + [x, 0], A([(26, 24), (26, 58), (14, 58)]) + [x, 0]]
W3 = lambda x: [A([(2, 32), (2, 17), (8, 6), (20, 0), (34, 0), (46, 6), (52, 17), (52, 34), (48, 43), (42, 48), (49, 54), (54, 64), (54, 81), (48, 93), (36, 100), (20, 100), (7, 93), (1, 82), (1, 66), (19, 66), (19, 78), (23, 85), (31, 85), (36, 79), (36, 65), (31, 57), (18, 56), (18, 41), (30, 41), (35, 35), (35, 22), (31, 15), (23, 15), (19, 21), (19, 32)]) + [x, 0]]
NUM = {('10', 'R'): poly([(0, 0), (24, 0), (24, 100), (24, 95), (7, 66), (7, 17), (0, 17)], *D0(34)), ('10', 'L'): poly([(0, 0), (24, 0), (24, 100), (7, 91), (7, 17), (0, 17)], *D0(34)), ('10', 'T'): poly([(0, 0), (24, 0), (24, 100), (6, 100), (6, 17), (0, 17)], *D0(34)),
       ('43', 'R'): poly(*D4R, *D3R), ('43', 'L'): poly(*D4L, *D3L), ('43', 'T'): poly(*W4(0), *W3(57))}
DROP = unit([band(curve([(6, 2), (6, 50), (14, 78), (34, 93), (58, 93), (80, 80), (90, 58), (82, 34), (62, 22), (50, 22)], 8), 12), band(curve([(30, 14), (30, 52), (38, 66), (52, 71), (65, 65), (68, 54), (62, 45), (50, 43)], 8), 11)])
STAR = lambda cx, cy, r, k=.3: A([(cx + (r if i % 2 == 0 else r*k)*math.sin(math.pi*i/4), cy - (r if i % 2 == 0 else r*k)*math.cos(math.pi*i/4)) for i in range(8)])
AVA = poly([(48, 0), (62, 0), (100, 100), (72, 78), (55, 34), (36, 80), (0, 100)])
CASTORE = poly([(46, 100), (30, 92), (14, 72), (4, 40), (0, 0), (18, 26), (30, 40), (22, 40), (36, 58), (30, 58), (42, 74), (48, 90)], [(54, 100), (70, 92), (86, 72), (96, 40), (100, 0), (82, 26), (70, 40), (78, 40), (64, 58), (70, 58), (58, 74), (52, 90)])
COMP = unit([A([(math.sin(math.pi*i/16)*(50 if i % 4 == 0 else 42 if i % 2 == 0 else 31), -math.cos(math.pi*i/16)*(50 if i % 4 == 0 else 42 if i % 2 == 0 else 31)) for i in range(32)]), ell(0, 0, 27)[::-1], ell(0, 0, 23)])


# ------------------------------------------------------------------ placements: (u, v) -> svg point
def box(x0, y0, x1, y1, sl=0., sk=0.):
    """sl: rise of the baseline per mm to the right (svg down positive); sk: slant of the letters."""
    xm = (x0+x1)/2; return lambda p: np.column_stack([x0 + p[:, 0]*(x1-x0) + sk*(1-p[:, 1])*(y1-y0), y0 + p[:, 1]*(y1-y0) + sl*(x0 + p[:, 0]*(x1-x0) - xm)])


def quad(a, b, c, d):                                                            # corners: top left, top right, bottom right, bottom left
    a, b, c, d = map(A, (a, b, c, d)); return lambda p: (a*(1-p[:, :1]) + b*p[:, :1])*(1-p[:, 1:]) + (d*(1-p[:, :1]) + c*p[:, :1])*p[:, 1:]


def from_front(xb, h, y0, y1, dx=None):
    """On a top surface, upright for somebody in front of the car: x of the letter bottoms, height rearward, y left end and right end. dx(y): sweep."""
    return lambda p: (lambda Y: np.column_stack([xb + (1-p[:, 1])*h + (dx(Y) if dx else 0), Y]))(y0 + p[:, 0]*(y1-y0))


def from_rear(xb, h, y0, y1, dx=None): return lambda p: (lambda Y: np.column_stack([xb - (1-p[:, 1])*h + (dx(Y) if dx else 0), Y]))(y0 + p[:, 0]*(y1-y0))


def ring(r0, r1, a0, a1):                                                         # angles clockwise from the top, letters stand outwards
    def f(p): a = np.radians(a0 + p[:, 0]*(a1-a0)); r = r1 - p[:, 1]*(r1-r0); return np.column_stack([r*np.sin(a), -r*np.cos(a)])
    return f


def sphere(az, el, w, h, rot=0.):
    """Decal on the helmet, sizes in degrees. rot 0: up is towards the crown; 180: read from behind across the crown."""
    a, e = math.radians(az), math.radians(el); c = A([math.cos(e)*math.cos(a), math.cos(e)*math.sin(a), math.sin(e)]); rt = A([-math.sin(a), math.cos(a), 0]); up = np.cross(c, rt); q = math.radians(rot)
    R, U = rt*math.cos(q) + up*math.sin(q), up*math.cos(q) - rt*math.sin(q)
    def f(p):
        x, y = (p[:, 0]-.5)*math.radians(w), (.5-p[:, 1])*math.radians(h); v = c + np.outer(np.tan(x), R) + np.outer(np.tan(y), U); v /= np.linalg.norm(v, axis=1)[:, None]
        return np.column_stack([np.degrees(np.unwrap(np.arctan2(v[:, 1], v[:, 0]))), -np.degrees(np.arcsin(v[:, 2]))])
    f.wrap = True; return f


class Sheet:
    def __init__(s, name, vb, bg=None): s.name, s.vb, s.o, s.defs, s.n, s.dp = name, vb, [], [], 0, 1; s.o += [f'<rect x="{vb[0]}" y="{vb[1]}" width="{vb[2]}" height="{vb[3]}" fill="{bg}"/>'] if bg else []
    def d(s, C): return ''.join('M' + 'L'.join(f'{x:.{s.dp}f} {y:.{s.dp}f}' for x, y in c) + 'Z' for c in C)
    def weave(s, size=6., a='#121215', b='#202024'):
        """Fill with a 2x2 twill, the bare carbon seen close by."""
        s.n += 1; k = f'w{s.n}'; u = size/2; s.defs.append(f'<pattern id="{k}" width="{4*u}" height="{4*u}" patternUnits="userSpaceOnUse"><rect width="{4*u}" height="{4*u}" fill="{a}"/>' + ''.join(f'<rect x="{x*u}" y="{y*u}" width="{u*1.02}" height="{u*1.02}" fill="{b}"/>' for y in range(4) for x in range(4) if (x+y) % 4 < 2) + '</pattern>'); return f'url(#{k})'
    def clip(s, P): s.n += 1; k = f'c{s.n}'; s.defs.append(f'<clipPath id="{k}"><path d="{s.d([A(P)])}"/></clipPath>'); return k
    def raw(s, C, fill, stroke=None, sw=0, drv=None, clip=None, rule='evenodd', op=None):
        e = f'<path d="{s.d(C)}" fill="{fill}" fill-rule="{rule}"' + (f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="miter" stroke-miterlimit="3" paint-order="stroke"' if stroke else '') + (f' opacity="{op}"' if op else '') + (f' data-driver="{drv}"' if drv else '') + '/>'
        s.o.append(f'<g clip-path="url(#{clip})">{e}</g>' if clip and not drv else f'<g clip-path="url(#{clip})" data-driver="{drv}">{e}</g>' if clip else e)
    def line(s, P, c, w, close=False): s.o.append(f'<path d="M{"L".join(f"{x:.{s.dp}f} {y:.{s.dp}f}" for x, y in A(P))}{"Z" if close else ""}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="butt"/>')
    def put(s, shape, T, fill, **k):
        C = [T(A(c)) for c in shape[0]]; s.raw(C, fill, **k)
        if getattr(T, 'wrap', 0): [s.raw([c + [o, 0] for c in C], fill, **k) for o in (-360, 360) if any(((c[:, 0]+o > -181) & (c[:, 0]+o < 181)).any() for c in C)]
    def word(s, t, T, fill, f='demi', track=0., **k): s.put(text(t, f, track), T, fill, rule='nonzero', **k)
    def save(s): open(os.path.join(OUT, s.name + '.svg'), 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(map(str, s.vb))}"><defs>{"".join(s.defs)}</defs>\n' + '\n'.join(s.o) + '\n</svg>\n')


SL, SR, TP, FR, WF = (-1300, -1200, 5700, 1200), (-4400, -1200, 5700, 1200), (-1300, -1000, 5700, 2000), (-1000, -1200, 2000, 1200), (-1300, -1000, 1000, 2000)


def rounder(P, corner=40.5, n=7):
    """Traced outline with its soft bends turned into curves; vertices that turn by more than `corner` degrees stay sharp."""
    P = A(P); m = len(P); d = np.roll(P, -1, 0) - P; a = np.degrees(np.arctan2(d[:, 1], d[:, 0])); turn = abs((a - np.roll(a, 1) + 180) % 360 - 180); K = np.where(turn > corner)[0]
    if len(K) < 2: K = A([0, m//2]).astype(int)
    out = []
    for i, k in enumerate(K):
        e = K[(i+1) % len(K)]; e = e + m if e <= k else e; Q = P[np.arange(k, e+1) % m]
        if len(Q) < 4: out.append(Q[:-1]); continue
        E = np.vstack([2*Q[0]-Q[1], Q, 2*Q[-1]-Q[-2]]); t_ = np.linspace(0, 1, n, endpoint=False)[:, None]
        for j in range(1, len(E)-2):
            p0, p1, p2, p3 = E[j-1:j+3]
            if np.linalg.norm(p2-p1) > 90 and min(np.linalg.norm(p1-p0), np.linalg.norm(p3-p2)) < 60 and j in (1, len(E)-3): out.append(p1[None]); continue
            l = np.linalg.norm(p2-p1); m1 = (p2-p0)/(np.linalg.norm(p2-p0)+1e-9)*l; m2 = (p3-p1)/(np.linalg.norm(p3-p1)+1e-9)*l
            out.append((2*t_**3-3*t_**2+1)*p1 + (t_**3-2*t_**2+t_)*m1 + (-2*t_**3+3*t_**2)*p2 + (t_**3-t_**2)*m2)
    return np.vstack(out)


def bwt(sh, T, out=13, fill=NAVY, edge=WHITE, clip=None):
    """BWT with its white outline. The three letters share one frame."""
    C = [A(c) for L in 'BWT' for c in BWT[L]]; U, _ = unit(C); Q = [T(c) for c in U]; sh.raw(Q, fill, stroke=edge, sw=out*2, clip=clip)
    if getattr(T, 'wrap', 0): [sh.raw([c + [o, 0] for c in Q], fill, stroke=edge, sw=out*2) for o in (-360, 360) if any(((c[:, 0]+o > -181) & (c[:, 0]+o < 181)).any() for c in Q)]


def businessolver(sh, T, col, bg, sw=0):
    """Round badge with a dancing figure, then the word. T covers badge + word (aspect about 8)."""
    F = lambda x0, y0, x1, y1: (lambda p: T(np.column_stack([x0 + p[:, 0]*(x1-x0), y0 + p[:, 1]*(y1-y0)])))
    sh.raw([F(0, .06, .13, 1)(c) for c in (ell(.5, .5, .5), ell(.68, .24, .11)[::-1], band([(.2, .5), (.42, .4), (.6, .46), (.86, .42)], .11)[::-1], band([(.5, .42), (.46, .62), (.3, .82)], .12)[::-1], band([(.5, .6), (.62, .7), (.6, .9)], .11)[::-1])], col)
    sh.word('businessolver', F(.155, 0, 1, .98), col, 'med', **(dict(stroke=col, sw=sw) if sw else {}))


def rsturbo(sh, T):
    """RSTURBO in wide square letters, then the barred 3E."""
    F = lambda x0, x1: (lambda p: T(np.column_stack([x0 + p[:, 0]*(x1-x0) + .012*(1-p[:, 1]), p[:, 1]]))); sh.word('RSTURBO', F(0, .69), WHITE, 'demi', .1, stroke=WHITE, sw=.35)
    for x0, x1, k in ((.72, .845, 0), (.865, .99, 1)):
        g = F(x0, x1); sh.raw([g(A([(0, a), (1, a), (1, a+.2), (0, a+.2)])) for a in (0, .4, .8)], WHITE); sh.raw([g(A([(.8, 0), (1, 0), (1, 1), (.8, 1)]) if k == 0 else A([(0, 0), (.2, 0), (.2, 1), (0, 1)]))], WHITE)


def pirelli(sh, T, col):
    w, _ = text('IRELLI', 'black'); sh.raw([T(c) for c in (A([(0, 0), (1, 0), (1, .1), (.985, .28), (.14, .28), (.14, .62), (.075, .62), (.075, 1), (0, 1)]), A([(.075, .3), (.1, .3), (.1, .46), (.075, .46)])[::-1])], col)
    sh.raw([T(c*[.835, .6] + [.165, .4]) for c in w], col, rule='nonzero')


def mercado(sh, T, Tt, col):
    sh.raw([T(ell(.5, .5, .5))], '#ffd100'); sh.raw([T(ell(.5, .5, .44, .4))], WHITE); sh.raw([T(A([(.06, .42), (.3, .34), (.5, .42), (.7, .34), (.94, .42), (.8, .66), (.62, .8), (.45, .78), (.2, .62)]))], '#f4c21b'); sh.raw([T(band(curve([(.1, .38), (.32, .42), (.5, .36), (.7, .5), (.72, .62)], 6), .05))], NAVY); sh.raw([T(c) for c in (band(ell(.5, .5, .47, .47, 40), .05),)], '#0a4e94')
    a, b = Tt; sh.word('mercado', a, col, 'demi'); sh.word('libre', b, col, 'demi')


def modo(sh, T, Tt, col):
    sh.raw([T(STAR(.46, .54, .46)), T(STAR(.46, .54, .25)[::-1]), T(STAR(.9, .14, .14))], col); sh.word('MODO', Tt, col, 'heavyi')


def fia_mark(sh, f, col=None):
    """FIA badge as on the chassis side: globe on the left, toothed wheel behind it on the right, FIA across both."""
    col = col or WHITE; hoop = lambda cx, rx, ry, w, a0=0, a1=360: np.vstack([ell(cx, .5, rx, ry, 60, a0, a1), ell(cx, .5, rx-w, ry-w*.8, 60, a0, a1)[::-1]])
    sh.raw([f(hoop(.62, .37, .485, .05, -78, 78))] + [f(A([[.62 + np.cos(a+d)*.32*r, .5 + np.sin(a+d)*.42*r] for r, d in ((.99, -.05), (.86, -.05), (.86, .05), (.99, .05))])) for a in np.linspace(-1.25, 1.25, 15)], col)
    sh.raw([f(hoop(.36, .355, .5, .035))], col)
    for rx in (.2, .06): sh.raw([f(hoop(.36, rx, .48, .018))], col, op=.8)
    for y in (.17, .83): w = .355*np.sqrt(1-((y-.5)/.5)**2); sh.raw([f(A([(.36-w, y-.012), (.36+w, y-.012), (.36+w, y+.012), (.36-w, y+.012)]))], col, op=.8)
    sh.word('FIA', (lambda p: f(p*[.86, .36] + [.08, .32])), col, 'heavyi', stroke='#0b0b0c', sw=7)


def msc_sun(sh, T):
    """The MSC sun with the small letters in its disc, readable in the close three-quarter photo."""
    sh.put(COMP, T, BLACK); sh.raw([T(ell(.5, .5, .31))], BLACK); sh.raw([T(ell(.5, .5, .265))], PINK); sh.word('m', (lambda p: T(p*[.3, .17] + [.35, .31])), BLACK, 'demi'); sh.word('SC', (lambda p: T(p*[.32, .18] + [.34, .52])), BLACK, 'demi')


def moser(sh, T, col, font='serifb', **k):
    """MOSER.WATCH in small capitals: M and W stand taller than the rest."""
    for w, a, b, y in (('M', 0, .155, 0), ('OSER.', .163, .505, .15), ('W', .512, .68, 0), ('ATCH', .672, 1, .15)): sh.word(w, (lambda p, a=a, b=b, y=y: T(p*[b-a, 1-y] + [a, y])), col, font, **k)


def globe(sh, T, col, bg):
    sh.raw([T(ell(.5, .5, .5))], col); sh.raw([T(A([(.12, .3), (.36, .12), (.5, .2), (.4, .42), (.3, .56), (.16, .5)])), T(A([(.55, .3), (.8, .22), (.94, .5), (.8, .74), (.66, .62), (.6, .44)])), T(A([(.36, .7), (.5, .62), (.56, .8), (.46, .95)]))], bg)


Z = np.load(os.path.join(HERE, 'out/atlas.npz')); META = json.loads(str(Z['meta'])); PATCH = {c['name']: Z[f'P{i}'] for i, c in enumerate(META)}
ch = PATCH['chassis']; mid = ch.shape[1]//2


def skin_y(x, z):
    """Half width of the survival cell at (x, z), upper side only."""
    u = np.interp(x, ch[:, 60, 0], np.arange(len(ch))); i0 = min(int(u), len(ch)-2); r = ch[i0]*(1-u+i0) + ch[i0+1]*(u-i0); r = r[r[:, 1] >= 0]; i = np.argmax(r[:, 1]); up = r[r[:, 2] >= r[i, 2]]; o = np.argsort(up[:, 2]); return float(np.interp(z, up[o, 2], up[o, 1]))


def skin_z(x, y):
    u = np.interp(x, ch[:, 60, 0], np.arange(len(ch))); i0 = min(int(u), len(ch)-2); r = ch[i0]*(1-u+i0) + ch[i0+1]*(u-i0); r = r[r[:, 1] >= 0]; i = np.argmax(r[:, 1]); up = r[r[:, 2] >= r[i, 2]]; o = np.argsort(up[:, 1]); return float(np.interp(y, up[o, 1], up[o, 2]))


def edge(name, yy, which='le'):
    P = PATCH[name].reshape(-1, 3); q = [P[abs(P[:, 1]-y) < 14, 0] for y in yy]; return A([v.min() if which == 'le' else v.max() for v in q])


# ------------------------------------------------------------------ zone lines, design (x, z)
COVER_LOW = [(1100, 632), (1400, 632), (1500, 632), (1620, 634), (1757, 635), (2000, 622), (2215, 596), (2340, 572), (2470, 538)]
BAND_TOP = [(2470, 538), (2513, 573), (2567, 613), (2647, 647), (2720, 664), (2753, 678), (2807, 716), (2850, 733), (2900, 740)]
BAND_LOW = [(3190, 640), (3150, 608), (3085, 603), (3027, 604), (2950, 597), (2905, 585), (2884, 571), (2866, 557), (2810, 547), (2740, 536), (2646, 529), (2540, 533), (2470, 538)]      # rear edge from the close three-quarter and overhead photos
POD_TOP = [(1098, 630), (1200, 630), (1340, 631), (1500, 617), (1620, 600), (1747, 570), (1940, 513), (2007, 504), (2207, 445), (2407, 381), (2593, 315), (2720, 278), (2767, 262), (2830, 238), (2905, 202)]
POD_LOW = [(2905, 202), (2600, 206), (2323, 205), (2007, 204), (1838, 203), (1640, 203), (1590, 210), (1547, 228), (1500, 262), (1407, 316), (1300, 370), (1193, 428), (1128, 462), (1098, 470)]
CAP = [(-880, 392), (-747, 420), (-500, 487), (-240, 553), (0, 588), (307, 633), (600, 644), (893, 651), (962, 658)]
LOWC = [(-1234, 264), (-1225, 267), (-1182, 282), (-1123, 307), (-1034, 336), (-953, 350), (-795, 377), (-636, 407), (-467, 438), (-405, 455), (-350, 465), (380, 468), (1130, 468), (1890, 468)]
CAP = [(-921, 97), (-1034, 93), (-1123, 82), (-1182, 68), (-1225, 42), (-1233, 0)]      # rounded front end of the blue cap, x and half width (front telephoto)
BAND_Z = [(-920, 378), (-861, 387), (-688, 429), (-576, 458), (-466, 487), (-340, 520), (-194, 559)]      # lower edge of the bare strip between pink and blue on the nose (close three-quarter photo)
PINK_Y = [(-880, 89), (-805, 95), (-685, 100), (-569, 104), (-437, 109), (-252, 117), (-88, 126), (0, 131), (103, 138), (300, 155), (600, 175), (760, 193), (900, 217), (916, 222)]
strip_w = lambda x: np.interp(x, [-880, -194, 0, 700, 850, 916], [11, 12, 11, 15, 12, 1])


def side(k):
    s = 1 if k == 'L' else -1; P = lambda L: [(s*x, -z) for x, z in L]; sh = Sheet(f'side_{k}', SL if k == 'L' else SR, CARB)
    cv = curve(COVER_LOW).tolist(); bt = curve(BAND_TOP, 6).tolist(); bl = BAND_LOW; pt = curve(POD_TOP, 6).tolist(); pl = curve(POD_LOW, 4).tolist()
    sh.raw([A(P(cv + bt + [(3400, 740), (3400, 1100), (1000, 1100), (1000, 649)]))], BLUE); sh.raw([A(P([(2470, 1100), (2900, 1100), (2900, 740)]))], BLUE)
    sh.raw([A(P(bt + [(3208, 760)] + bl))], PINK); sh.raw([A(P(pt + pl))], PINK)
    sh.line(P(bt), BLACK, 7); sh.line(P(cv), BLACK, 4); sh.line(P(pt[8:]), BLACK, 4)
    ft = [(1524, 778), (1552, 803), (1590, 818), (1640, 810), (1700, 793), (1790, 765), (1850, 744), (1880, 732)]; sh.raw([A(P([(x, z+6) for x, z in ft] + [(x, z-8) for x, z in ft[::-1]]))], CARB)
    sh.raw([A(P([(1700, 1040), (1812, 1040), (1806, 930), (1812, 840), (1700, 840)]))], CARB)
    clip = sh.clip(A(P([(x, z-3) for x, z in pt] + [(2905, 150), (1098, 150)])))
    if k == 'R':
        q = lambda L: A([(-2270 + x/2.2, -570 + y/2.2) for x, y in L])
        B = [[(140, 262), (380, 214), (440, 198), (480, 200), (500, 212), (512, 235), (510, 290), (500, 320), (480, 355), (443, 402), (475, 425), (505, 470), (520, 520), (522, 560), (510, 600), (480, 640), (440, 665), (415, 670), (108, 648), (118, 480)], [(265, 282), (330, 280), (345, 298), (340, 325), (318, 345), (266, 345)], [(250, 473), (325, 472), (350, 490), (358, 515), (350, 540), (330, 556), (250, 556)]]
        W = [[(527, 185), (695, 157), (705, 190), (738, 388), (818, 143), (948, 135), (985, 392), (1080, 130), (1245, 125), (1240, 150), (1200, 290), (1160, 390), (1110, 480), (1060, 545), (1020, 590), (990, 602), (900, 625), (872, 632), (880, 560), (872, 480), (864, 437), (850, 470), (825, 550), (790, 620), (760, 660), (635, 668), (620, 600), (600, 500), (575, 380), (545, 240)]]
        T = [[(1275, 122), (1573, 122), (1535, 325), (1450, 325), (1430, 400), (1400, 465), (1350, 530), (1255, 612), (1120, 612), (1190, 560), (1240, 510), (1268, 455), (1285, 390), (1285, 325), (1210, 325), (1240, 230)]]
    else:
        q = lambda L: A([(1530 + x/2.2, -540 + (y-754)/2.2) for x, y in L])
        B = [[(95, 848), (375, 848), (420, 862), (460, 890), (490, 940), (502, 990), (500, 1050), (490, 1120), (478, 1155), (510, 1175), (570, 1225), (625, 1290), (640, 1325), (470, 1325), (380, 1240), (255, 1172), (200, 1100), (180, 1060), (150, 960)], [(278, 1003), (335, 1003), (352, 1030), (360, 1060), (350, 1088), (300, 1090), (290, 1050)]]
        W = [[(468, 850), (640, 852), (665, 920), (742, 1115), (765, 860), (893, 865), (910, 900), (978, 1105), (1025, 878), (1195, 905), (1170, 990), (1145, 1110), (1115, 1250), (1085, 1390), (1020, 1395), (965, 1380), (930, 1330), (895, 1250), (864, 1160), (855, 1200), (862, 1340), (770, 1330), (700, 1310), (650, 1260), (610, 1190), (570, 1080), (520, 960)]]
        T = [[(1215, 895), (1360, 920), (1530, 975), (1530, 1040), (1440, 1038), (1448, 1100), (1462, 1200), (1465, 1290), (1458, 1380), (1285, 1390), (1292, 1290), (1285, 1160), (1262, 1035), (1185, 1030), (1200, 960)]]
    L = [q(rounder(c)) for l in (B, W, T) for c in l]; sh.raw([q(rounder(c)) for c in B[1:]], WHITE, clip=clip); sh.raw(L, NAVY, stroke=WHITE, sw=26, clip=clip)
    put, word = sh.put, sh.word
    if k == 'R':
        put(traced('eni_dog'), box(-2647, -930, -2193, -758, -.03), WHITE); put(unit([A(ALP)*[-1, 1]]), box(-1960, -969, -1863, -911), WHITE)
        mercado(sh, box(-2464, -687, -2364, -623), (box(-2355, -697, -2209, -668, -.03), box(-2355, -661, -2286, -633, -.03)), WHITE)
        put(AVA, box(-2124, -711, -2076, -668), WHITE); word('avature', box(-2068, -708, -1871, -676, -.02), WHITE, 'med'); modo(sh, box(-1742, -715, -1683, -667), box(-1673, -703, -1571, -671, 0, .06), WHITE)
        msc_sun(sh, box(-1490, -582, -1416, -498)); put(traced('msc'), box(-1416, -585, -1224, -509, -.07), BLACK)
        word('ADA', box(-2547, -300, -2420, -250), BLACK, 'serifb'); word('COSMETICS', box(-2547, -246, -2420, -232), BLACK, 'med', .08)
        globe(sh, box(-2308, -393, -2258, -346), WHITE, PINK); word('CHANGE', box(-2367, -336, -2264, -316), BLACK, 'dinc'); word('WORLD', box(-2345, -315, -2266, -297), BLACK, 'dinc'); word('THE', box(-2367, -311, -2349, -300), BLACK, 'dinc'); word('sip by sip', box(-2340, -293, -2262, -271, -.08), WHITE, 'script'); word('#windhagernxt', box(-2377, -250, -2260, -236), BLACK, 'med')
        word('JAAQ', box(-2324, -192, -2227, -176), WHITE, 'demi'); word('TRAK RACER', box(-2191, -193, -2040, -174), WHITE, 'cheavyi'); word('MISSION', box(-2007, -192, -1860, -174), WHITE, 'demi'); word('Delphi', box(-1831, -203, -1653, -153), WHITE, 'din')
        put(CASTORE, box(-1650, -795, -1600, -757), WHITE); word('CASTORE', box(-1655, -752, -1595, -744), WHITE, 'med', .05)
    else:
        put(traced('eni_dog'), box(2193, -922, 2673, -748, .02), WHITE); put(unit([A(ALP)]), box(1893, -977, 1967, -925), WHITE)
        mercado(sh, box(2247, -700, 2344, -640), (box(2351, -693, 2500, -663, .03), box(2351, -657, 2422, -629, .03)), WHITE)
        put(AVA, box(1920, -711, 1970, -668), WHITE); word('avature', box(1978, -704, 2167, -672, .02), WHITE, 'med'); modo(sh, box(1575, -716, 1634, -670), box(1645, -705, 1747, -673, 0, .06), WHITE)
        msc_sun(sh, box(1259, -583, 1328, -511)); put(traced('msc'), box(1328, -575, 1513, -505, .05), BLACK)
        word('ADA', box(2443, -288, 2567, -238), BLACK, 'serifb'); word('COSMETICS', box(2443, -233, 2567, -219), BLACK, 'med', .08)
        globe(sh, box(2322, -378, 2372, -331), WHITE, PINK); word('CHANGE', box(2273, -322, 2376, -302), BLACK, 'dinc'); word('WORLD', box(2297, -300, 2378, -282), BLACK, 'dinc'); word('THE', box(2273, -296, 2293, -285), BLACK, 'dinc'); word('sip by sip', box(2310, -278, 2390, -256, .03), WHITE, 'script'); word('#windhagernxt', box(2273, -236, 2393, -222), BLACK, 'med')
        word('Delphi', box(1656, -197, 1833, -147), WHITE, 'din'); word('MISSION', box(1867, -190, 2009, -172), WHITE, 'demi'); word('TRAK RACER', box(2033, -190, 2184, -171), WHITE, 'cheavyi'); word('JAAQ', box(2220, -190, 2318, -174), WHITE, 'demi')
        put(CASTORE, box(1600, -795, 1650, -757), WHITE); word('CASTORE', box(1595, -752, 1655, -744), WHITE, 'med', .05)
    sh.save()


def arms():
    """ALPINE on the upper front wishbones, read from behind (T-cam stills and the overhead photo)."""
    for k, s in (('L', 1), ('R', -1)):
        G = PATCH[f'arm_label_{k}']; o = np.argsort(G[:, 1, 1]); dx = lambda Y: np.interp(Y, G[o, 1, 1], G[o, 1, 0]); a, b = (538, 264) if k == 'L' else (-264, -538)
        sh = Sheet(f'top.arm_label_{k}', (-120, -620, 240, 1240), CARB); sh.word('ALPINE', from_rear(9, 17, a, b, dx=dx), WHITE, 'demi', .12); sh.save()


def airbox_sides():
    """The airbox has its own front sheet, so it needs its own sides too: blue with the Alpine arrow, which points forward on both sides."""
    for k, b, m in (('L', (1893, -977, 1967, -925), 1), ('R', (-1960, -969, -1863, -911), -1)): sh = Sheet(f'side_{k}.airbox', SL if k == 'L' else SR, BLUE); x = sorted([m*1770, m*1836]); sh.raw([A([(x[0], -1030), (x[1], -1030), (x[1], -840), (x[0], -840)])], CARB); sh.put(unit([A(ALP)*[m, 1]]), box(*b), WHITE); sh.save()


def fin(k):
    sh = Sheet(f'side_{k}.fin', SL if k == 'L' else SR, CARB)
    for n, bx in ((('43', (-3229, -866, -3030, -660)) if k == 'R' else ('43', (3006, -878, 3203, -701))), (('10', (-3240, -867, -3093, -668)) if k == 'R' else ('10', (3030, -876, 3178, -696)))): sh.put(NUM[n, k], box(*bx), WHITE, drv=n)
    sh.save()


def chassis_side(k):
    s = 1 if k == 'L' else -1; P = lambda L: A([(s*x, -z) for x, z in L]); sh = Sheet(f'side_{k}.chassis', SL if k == 'L' else SR, CARB); lo = curve(LOWC, 4).tolist(); cx = np.linspace(-880, 916, 120); py = np.interp(cx, *zip(*PINK_Y)); cp = [(x, skin_z(x, y_)) for x, y_ in zip(cx, py)]; cs = [(x, skin_z(x, y_ + strip_w(x)*1.25)) for x, y_ in zip(cx, py)]; bz = curve(BAND_Z, 6); cs = [(x, z if x > -60 else (lambda k: z*k + float(np.interp(x, bz[:, 0], bz[:, 1]))*(1-k))(np.clip((x+194)/134, 0, 1))) for x, z in cs]
    sh.raw([P(lo + [(1890, 1100), (-1234, 1100)])], BLUE); sh.raw([P([(-930, 375)] + cp + [(916, 1000), (-930, 1000)])], PINK); sh.raw([P(cp + cs[::-1])], CARB)
    if k == 'L':
        sh.put(unit([A(ALP)]), box(613, -573, 847, -447), WHITE); moser(sh, box(645, -623, 848, -601), WHITE, 'serifb'); sh.raw([rrect(622, -624, 637, -600, 4)], '#3f8fc0'); fia, et = (-365, -407, -185, -306), (-719, -392, -450, -339)
    else:
        sh.put(unit([A(ALP)*[-1, 1]]), box(-872, -573, -638, -447), WHITE); moser(sh, box(-840, -623, -633, -601), WHITE, 'serifb'); sh.raw([rrect(-864, -624, -848, -600, 4)], '#3f8fc0'); fia, et = (185, -407, 365, -306), (450, -392, 719, -339)
    sh.word('‹etoro›', box(*et), WHITE, 'med'); fia_mark(sh, box(*fia)); sh.save()


def castore_decals():
    """The mark beside the cockpit straddles the edge between chassis and pod: projected along the T-camera's line of sight."""
    sh = Sheet('decal_castore', (0, 0, 64, 32)); sh.dp = 2; sh.put(CASTORE, box(2, 2, 62, 21), WHITE, stroke=WHITE, sw=2.4); sh.word('CASTORE', box(5, 24.6, 59, 31.4), WHITE, 'bold', .08); sh.save()


def chassis_top():
    sh = Sheet('top.chassis', TP, BLUE); xs = np.linspace(-880, 916, 60); y = np.interp(xs, *zip(*curve(PINK_Y, 6)))
    w = strip_w(xs)*1.25; nose = ell(-880, 0, 74, y[0], 24, 90, 270)[::-1]                                  # rounded front of the pink field, from y+ to y-
    rear = [(928, 192), (960, 190), (1003, 151), (966, 129), (944, 89), (936, 40), (936, -40), (944, -89), (966, -129), (1003, -151), (960, -190), (928, -192)]      # stepped rear end, read from the T-camera
    out = np.vstack([np.column_stack([xs, -y-w]), np.column_stack([xs, y+w])[::-1], ell(-880, 0, 84, y[0]+w[0], 24, 90, 270)]); sh.raw([out], CARB)
    sh.raw([np.vstack([np.column_stack([xs, -y]), rear[::-1], np.column_stack([xs, y])[::-1], ell(-880, 0, 74, y[0], 24, 90, 270)])], PINK)
    cap = curve(CAP + [(x, -y) for x, y in CAP[-2::-1]], 8); sh.raw([np.vstack([[(-1300, -200), (-1300, 200), (-921, 200)], cap, [(-921, -200)]])], CARB)         # bare tip
    F = from_front; T = lambda c, h, w, off=0: F(c-h/2, h, off-w/2, off+w/2)
    sh.put(unit([A(ALP)]), T(-1062, 76, 146), WHITE); sh.put(traced('eni_dog'), T(-772, 64, 177), BLACK); sh.raw([ell(-822, 8, 18, 21)], '#e8e021'); sh.raw([ell(-822, 8, 7, 9)], '#6b6a16')
    sh.put(COMP, T(-685, 46, 46, -67), BLACK); sh.put(traced('msc'), T(-685, 46, 124, 27), BLACK); pirelli(sh, T(-618, 36, 181), BLACK)
    sh.put(poly([(0, 100), (48, 0), (66, 38), (100, 100), (78, 100), (50, 48), (24, 100)]), T(-554, 32, 52, -46), BLACK); sh.word('ARCTIC', F(-552, 14, -14, 73), BLACK, 'demi'); sh.word('WOLF', F(-570, 14, -14, 58), BLACK, 'demi')
    sh.word('CATO', F(-474, 26, -73, 73), BLACK, 'med', .06); sh.word('NETWORKS', F(-486, 7, -50, 50), BLACK, 'med', .2); bwt(sh, F(-284, 54, -86, 86), 6); sh.put(DROP, F(-214, 72, -34, 34), NAVY, stroke=WHITE, sw=7)
    sh.put(NUM['10', 'T'], F(82, 140, -74, 74), BLACK, drv='10'); sh.put(NUM['43', 'T'], F(82, 140, -78, 78), BLACK, drv='43')
    for k in (-1, 1): sh.line([(-20, k*108), (245, k*130)], '#c06f98', 1.6)                                    # access panel
    sh.line([(-20, -108), (-20, 108)], '#c06f98', 1.6); sh.line([(245, -130), (245, 130)], '#c06f98', 1.6)
    sh.word('ALPINE', lambda p: np.column_stack([696 - p[:, 0]*236, -11 + (1-p[:, 1])*22]), BLACK, 'demi', .3)      # wide wordmark between the halo foot and the camera dome (overhead photo)
    sh.put(([ell(.5, .5, .5)], 1), box(632, 106, 682, 156), '#f0dc28', drv='43'); sh.put(([ell(.5, .5, .33)], 1), box(632, 106, 682, 156), WHITE, drv='43'); sh.put(([ell(.5, .5, .14, .2)], 1), box(632, 106, 682, 156), BLACK, drv='43')      # round sticker on Colapinto's car (overhead photo)
    # marks read from the driver's side, placed by tracing T-camera pixels onto the surface
    sh.raw([A([(935, -40), (943, -89), (965, -129), (1002, -151), (1036, -160), (1075, -160), (1075, 160), (1036, 160), (1002, 151), (965, 129), (943, 89), (935, 40)])], BLACK)
    bwt(sh, quad((865, 167), (843, 54), (883, 49), (925, 160)), 3); bwt(sh, quad((843, -56), (879, -163), (925, -158), (888, -46)), 3)
    sh.word('ALPINE', (lambda p: np.column_stack([1352 - p[:, 0]*118, 177.5 + (1-p[:, 1])*14.5])), WHITE, 'demi', .1); sh.save()
    sh = Sheet('top.dash_hood', TP, '#050505'); sh.word('‹etoro›', from_rear(990, 20, 41, -43), WHITE, 'demi'); sh.save()
    # tip seen from the front: carbon, blue cap with the white A above it
    sh = Sheet('front.chassis', FR, CARB); c = curve([(99, 400), (97, 376), (93, 340), (82, 307), (68, 282), (42, 267), (0, 264), (-42, 267), (-68, 282), (-82, 307), (-93, 340), (-97, 376), (-99, 400)], 6)*[1, -1]; sh.raw([np.vstack([[(99, -1200)], c, [(-99, -1200)]])], BLUE); sh.save()


def body_top():
    """Only the bare ledge beside the cockpit front with the hotel's name; everything else on the body comes from the sides."""
    sh = Sheet('top', TP); E = [(1128, 512), (1150, 532), (1204, 562), (1284, 598), (1375, 616), (1500, 623), (1672, 646), (1908, 634), (2100, 606), (2243, 580), (2400, 524), (2505, 482), (2700, 408), (2867, 346), (3100, 278), (3345, 208)]
    e = curve(E, 6)
    for c in (1, -1):
        f = e[e[:, 0] > 1480]; sh.raw([np.vstack([f*[1, c], [(3345, c*150), (3100, c*170), (2867, c*215), (2505, c*295), (2100, c*336), (1880, c*350), (1480, c*350)]])], CARB)      # bare ramp
        f = e[(e[:, 0] < 1575) & (e[:, 0] > 1204)]; sh.raw([np.vstack([f*[1, c], [(1470, c*350), (1470, c*200), (980, c*200), (980, c*330), (1078, c*362), (1114, c*430), (1160, c*500), (1196, c*545)]])], BLUE)                                                                          # blue shoulder ahead of it
    sh.save()
    for k in 'LR':                                                             # mirror stalk: hotel name on top, RSTURBO on the front edge
        c = 1 if k == 'L' else -1; sh = Sheet(f'top.stalk_label_{k}', TP); sh.raw([A([(900, c*180), (1100, c*180), (1100, c*560), (900, c*560)])], sh.weave(5.)); m = c*277; sh.word('THE VENETIAN RESORT', from_rear(1026, 12, m+79, m-79), WHITE, 'serifb'); sh.word('LAS VEGAS', from_rear(1037, 7, m+22, m-22), WHITE, 'serifb', .05)
        f = from_rear(1011, 20, m+21, m-21); sh.raw([f(A([(.02, .45), (.12, .2), (.34, .1), (.42, 0), (.56, .02), (.62, .16), (.86, .2), (1, .34), (.95, .5), (.9, .42), (.86, .6), (.95, .95), (.8, .95), (.72, .66), (.46, .68), (.42, .95), (.28, .95), (.28, .66), (.14, .95), (.02, .95), (.12, .62)]))], WHITE); sh.save()
        sh = Sheet(f'front.stalk_label_{k}', FR, CARB); m = c*330; rsturbo(sh, box(m-50, -689, m+50, -679.5)); sh.save()


def wings():
    sh = Sheet('wing_front', WF, CARB); yy = np.linspace(75, 640, 30)
    L0, L1, T1 = [np.poly1d(np.polyfit(yy, edge(n, yy, w), 3)) for n, w in (('fw0', 'le'), ('fw1_L', 'le'), ('fw1_L', 'te'))]; y2 = np.linspace(12, 566, 60); L2, T2 = [(lambda E: lambda y: np.interp(y, y2, E))(np.convolve(np.pad(edge('fw2_L', y2, w), 3, 'edge'), np.ones(7)/7, 'valid')) for w in ('le', 'te')]
    for c in (1, -1):
        y = np.linspace(70, 560, 24); sh.raw([np.vstack([np.column_stack([L1(y)+12, c*y]), np.column_stack([L2(y) + 10, c*y])[::-1]])], PINK)
        y = np.linspace(10, 556, 40); fld = np.vstack([np.column_stack([L2(y)+24, c*y]), np.column_stack([T2(y)+26, c*y])[::-1]]); sh.raw([fld], PINK); cl = sh.clip(fld)
        a, b = (88, 536) if c > 0 else (-474, -38); bwt(sh, lambda p: (lambda Y: np.column_stack([L2(abs(Y)) + (T2(abs(Y))-L2(abs(Y)))*(.17 + .77*from_front(0, 1, 0, 1)(p)[:, 0]), Y]))(from_front(0, 1, a, b)(p)[:, 1]), 8, clip=cl)      # the letters fill the chord and follow its arch
        a, b = (352, 482) if c > 0 else (-482, -352); sh.put(traced('eni_dog'), from_front(24, 46, a, b, dx=lambda Y: L0(abs(Y))), WHITE); a, b = (62, 318) if c > 0 else (-318, -62); businessolver(sh, from_front(34, 33, a, b, dx=lambda Y: L0(abs(Y))), WHITE, CARB)
    sh.save()
    sh = Sheet('wing_rear_top', (3500, -700, 700, 1400), CARB); sh.raw([A([(3652, -545), (4040, -545), (4040, 545), (3652, 545)])], PINK); bwt(sh, from_front(3760, 238, -470, 440), 14); sh.save()
    ringm = lambda sh, y, z: sh.raw([ell(y, -z, 8.5), ell(y, -z, 4.6)[::-1], ell(y, -z, 2)], WHITE)      # white target stickers in the corners of the rear wing
    sh = Sheet('front.rw0', FR, CARB); [ringm(sh, *c) for c in ((523, 853), (-523, 853), (50, 832), (-50, 832))]; sh.save()
    for k in 'LR': c = 1 if k == 'L' else -1; sh = Sheet(f'front.rw_corner_{k}', FR, CARB); [ringm(sh, c*y, z) for y, z in ((539, 916), (553, 890))]; sh.save()
    sh = Sheet('wing_rear', FR, CARB)
    for ch_, a, b in (('A', -359, -252), ('L', -226, -137), ('P', -115, -8), ('I', 18, 44), ('N', 74, 204), ('E', 244, 337)): sh.word(ch_, box(a, -923, b, -864), WHITE, 'demi')
    sh.save()


def endplates(k):
    s = 1 if k == 'L' else -1; P = lambda L: A([(s*x, -z) for x, z in L]); sh = Sheet(f'endplates_{k}', SL if k == 'L' else SR, CARB)
    fp = P([(-467, 367), (-538, 367), (-542, 346), (-557, 326), (-656, 320), (-757, 320), (-782, 330), (-828, 329), (-888, 293), (-953, 247), (-994, 208), (-1004, 172), (-923, 157), (-671, 151), (-396, 151), (-421, 207), (-455, 282)]); sh.raw([fp], PINK)
    sh.put(traced('adobe'), box(515, -278, 863, -193) if k == 'R' else box(-863, -278, -515, -193), BLACK)
    sh.raw([P([(4144, 724), (3920, 694), (3686, 650), (3560, 660), (3560, 928), (4144, 930)])], PINK)
    sh.put(traced('eni_dog'), box(-4082, -902, -3657, -748) if k == 'R' else box(3653, -908, 4072, -754), BLACK); b = (-4070, -644, -3850, -608) if k == 'R' else (3850, -645, 4070, -609); sh.word('INDRA', box(*b), WHITE, 'demi', .08); m = (b[0]+b[2])/2; f = box(m-53, -591, m+53, -541)
    sh.raw([f(band(curve([(0, .05), (.3, .3), (.5, .42), (.7, .3), (1, .05)], 6), .15)), f(band(curve([(0, .95), (.3, .7), (.5, .6), (.7, .7), (1, .95)], 6), .15))], WHITE); sh.save()
    # inner faces: seen from the other side
    o = 'R' if k == 'L' else 'L'; sh = Sheet(f'side_{o}.rw_endplate_{k}', SR if o == 'R' else SL, CARB); g = (lambda a, b, c, d: box(a, b, c, d)) if o == 'R' else (lambda a, b, c, d: box(-c, b, -a, d))
    a, b = (-4095, -4022) if o == 'R' else (-3790, -3717); sh.put(COMP, g(-4095, -712, -4010, -622) if o == 'R' else box(3715, -712, 3800, -622), WHITE); sh.put(traced('msc'), g(-3995, -708, -3745, -626) if o == 'R' else box(3815, -708, 4065, -626), WHITE); sh.word('EURODATACAR', g(-4050, -580, -3775, -553) if o == 'R' else box(3775, -580, 4050, -553), WHITE, 'demi', .1); sh.save()
    sh = Sheet(f'side_{o}.fw_endplate_{k}', SR if o == 'R' else SL, CARB); sh.save(); sh = Sheet(f'front.fw_endplate_{k}', FR, CARB); sh.save()


CREASE = [(1050, 845), (1099, 845), (1124, 844), (1175, 844), (1212, 847), (1262, 846), (1298, 844), (1333, 833), (1361, 815), (1385, 798)]        # light line on the inner face, x and z


def crest(sh, f, c, d):
    """Coat of arms on the hoop and on Gasly's helmet (two photos): shield with a hatched chevron and small figures. The figures are too small to read and are drawn as simple marks."""
    P = lambda *q: f(A(q)); o = [(0, 0), (1, 0), (1, .8), (.5, 1), (0, .8)]; i = [(.03, .04), (.97, .04), (.97, .78), (.5, .955), (.03, .78)]; sh.raw([P(*o), P(*i)[::-1]], c)
    for k in (-1, 1):
        for j in range(8): a = j/7; x0, y0, x1, y1 = .5, .1 + .3*a, .5 + k*(.46 - .2*a), .7 + .15*a; sh.raw([P((x0, y0), (x1, y1), (x1, y1+.022), (x0, y0+.022))], c)
        x = .5 + k*.33; sh.raw([P((x-.05, .14), (x-.01, .2), (x, .11), (x+.02, .2), (x+.05, .16), (x+.03, .3), (x+.05, .36), (x-.04, .34), (x-.02, .26))], d)
    for x, y in ((.5, .5), (.42, .6), (.58, .6)): sh.raw([f(ell(x, y, .022, .035))], d)
    for x in (.36, .64): sh.raw([f(ell(x, .76, .05, .07)), f(ell(x, .76, .028, .042))[::-1]], d)
    sh.raw([P((.46, .7), (.49, .74), (.5, .67), (.52, .74), (.55, .7), (.53, .82), (.55, .88), (.46, .87), (.47, .8))], d)


def halo():
    """Pink over the top and the outer side; the inner face is bare weave with a crease, and the sponsors sit on the black band under it. Read from the T-cameras of both cars."""
    C = PATCH['halo_ring']; mid_ = C.mean(1); line = mid_[:, :2]; d = np.gradient(line, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.column_stack([-d[:, 1], d[:, 0]]); cen = A([1500, 0]); n *= np.sign(((cen-line)*n).sum(1))[:, None]        # n points to the driver
    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]); c0 = arc[np.argmin(line[:, 0])]; al = arc - c0
    if line[-1, 1] < 0: raise SystemExit('halo ring runs the other way round')
    at = lambda s_, off: np.column_stack([np.interp(s_, al, line[:, i]) + np.interp(s_, al, n[:, i])*off for i in (0, 1)])
    front = [abs(al) < 330]; sy = lambda y: float(np.interp(y, line[front[0], 1], al[front[0]])); sx = lambda x, c: float(np.interp(x, line[al*c >= 0, 0][::c], (al[al*c >= 0])[::c]))
    sh = Sheet('top.halo', TP); sh.raw([A([(900, -500), (2100, -500), (2100, 500), (900, 500)])], sh.weave(6.)); sh.raw([A([(700, -150), (1062, -150), (1062, 150), (700, 150)])], PINK); so, si = [(sx(1319, c), sx(1362, c)) for c in (1, -1)], None
    a1, b1 = so[0]; a2, b2 = so[1]; sh.raw([np.vstack([at(np.linspace(a2, a1, 60), -60), at(np.linspace(b1, b2, 60), np.interp(abs(np.linspace(b1, b2, 60)), [0, 200, 290, 330, 410], [40, 24, 16, 16, 20]))])], PINK)
    for c in (1, -1):                                                          # thin pink line that runs back along the outer edge
        s_ = np.linspace(sx(1350, c), sx(1505, c), 30); sh.raw([np.vstack([at(s_, -60), at(s_, np.interp(abs(s_), [abs(s_[0]), abs(s_[-1])], [-9, -15]))[::-1]])], PINK)
    along = lambda s0, s1, off, h: (lambda p: at(s0 + p[:, 0]*(s1-s0), off + p[:, 1]*h - h))                                   # read from behind: letters stand outwards, off = foot of the letters towards the driver
    sh.put(traced('eni_dog'), along(sy(212), sy(117), 19, 28), BLACK, stroke=BLACK, sw=.5); sh.put(COMP, along(sy(-125), sy(-152), 18, 26), BLACK); sh.put(traced('msc'), along(sy(-157), sy(-221), 18, 23), BLACK, stroke=BLACK, sw=.6)
    sh.put(traced('adobe'), quad((1462, 303), (1386, 288), (1390, 268), (1472, 279)), WHITE); sh.save()
    for k in 'LR': f = Sheet(f'top.fairing_in_{k}', TP); f.raw([A([(1400, -500), (1900, -500), (1900, 500), (1400, 500)])], f.weave(6.)); f.save()
    sh = Sheet('front.halo', FR, PINK); crest(sh, box(-37, -881, 37, -858), '#5c2140', '#33101f'); sh.save()
    # inner face, front part seen from behind: svg x = -y
    xs = np.linspace(-330, 330, 80); lx = at(xs, 27)[:, 0]; Y = -line[front[0], 1]; X_ = lambda y: np.interp(-y, line[front[0], 1], line[front[0], 0]); u = np.linspace(-235, 235, 70); cr = np.interp(X_(u)+20, *zip(*CREASE))
    sh = Sheet('rear.halo', FR); sh.raw([A([(-500, -1000), (500, -1000), (500, -600), (-500, -600)])], sh.weave(6.)); sh.raw([np.vstack([np.column_stack([u, -(np.interp(abs(u), [0, 165, 215, 235], [870, 871, 884, 890]))]), [(235, -960), (-235, -960)]])], PINK)
    sh.raw([np.vstack([np.column_stack([u, -cr]), [(235, -700), (-235, -700)]])], BLACK); sh.line(np.column_stack([u, -cr]), '#96969c', 1.2)
    sh.raw([A([(-50, -845), (73, -845), (59, -800), (-40, -800)])], PINK); sh.put(DROP, box(-22, -841, -9, -824), NAVY); bwt(sh, box(-5, -840, 44, -826), 0.1, NAVY, NAVY)
    rsturbo(sh, box(-167, -842, -66, -832, -.02)); moser(sh, box(98, -843.5, 177, -830.5, .0), WHITE, 'serifb', stroke=WHITE, sw=.5); sh.raw([rrect(86, -841, 94, -831, 3)], '#55555a'); sh.save()
    for k in 'LR':
        s = 1 if k == 'L' else -1; sh = Sheet(f'side_{k}.halo', SL if k == 'L' else SR, PINK); sh.raw([A([(s*1592, -900), (s*2000, -900), (s*2000, -600), (s*1480, -600), (s*1506, -768)])], BLACK); T = (lambda a, b, c, d: box(a, b, c, d)) if k == 'L' else (lambda a, b, c, d: box(-c, b, -a, d)); sl = .09*s; businessolver(sh, (T(1322, -824, 1504, -796) if k == 'L' else box(-1504, -824, -1322, -796, -.1)) if k == 'R' else box(1322, -824, 1504, -796, .1), BLACK, PINK)
        par = T(785, -742, 806, -712); sh.raw([par(A([(.2, .1), (.5, 0), (.85, .1), (.95, .4), (.8, .8), (.55, 1), (.45, .6), (.2, .45), (0, .5)]))], BLACK); sh.save()
        w = 710; sh = Sheet(f'decal_halo_in_{k}', (0, 0, w, 250)); rz = lambda x: np.interp(x, *zip(*[(a, b) for a, b in sorted((q[0], q[2]) for q in mid_[al*s > 0])])); x0 = 1200 if k == 'L' else 1208; wx = np.linspace(x0, 1899, 90)                 # inner face of one arm, as the driver sees it
        X = (lambda x: 1900-x) if k == 'L' else (lambda x: x-1190); Zv = lambda z: 905-z; cx = np.linspace(1208, 1385, 40); cz = np.interp(cx, *zip(*CREASE))
        sh.raw([np.vstack([[(X(x), Zv(rz(x)+19)) for x in wx], [(X(1899), 250), (X(x0), 250)]])], sh.weave(6.))
        sh.raw([np.vstack([[(X(x), Zv(z)) for x, z in zip(cx, cz)], [(X(1385), 250), (X(1208), 250)]])], BLACK); sh.line([(X(x), Zv(z)) for x, z in zip(cx, cz)], '#96969c', 1.2)
        if k == 'L': businessolver(sh, quad(*[(X(x), Zv(z)) for x, z in ((1300, 842.5), (1210, 845), (1210, 832), (1300, 825.5))]), WHITE, BLACK, .7)
        sh.save()


def small_parts():
    for k in 'LR':
        s = 1 if k == 'L' else -1; sh = Sheet(f'side_{k}.board_{k}', SL if k == 'L' else SR, CARB); sh.word('MAVIS.COM', box(727, -362, 1049, -330) if k == 'L' else box(-1049, -362, -727, -330), YEL, 'cheavyi'); sh.save()
        # mirror housings: bare carbon (the colours in the T-camera stills are the pod's reflection in the glass)
        sh = Sheet(f'front.mirror_{k}', FR, CARB); sh.save(); 
    sh = Sheet('front.airbox', FR, CARB); sh.save()
    sh = Sheet('front.headrest', FR, BLUE)
    for c in (1, -1): m = c*211; sh.put(DROP, box(m-36, -728, m+37, -683), PINK); bwt(sh, box(m-32, -677, m+33, -664), .1, PINK, PINK)
    sh.save()
    # black mouth surround: everything on the front of the pod that lies inside the pink corner
    for k in 'LR':
        c = 1 if k == 'L' else -1; sh = Sheet(f'decal_mouth_{k}', (0, 0, 440, 460)); X = (lambda y: y-220) if k == 'L' else (lambda y: 660-y)
        sh.raw([A([(X(y), 680-z) for y, z in curve([(225, 668), (470, 640), (560, 632), (584, 612), (590, 560), (580, 520), (538, 490), (470, 470), (436, 452), (440, 372), (452, 316), (470, 250)], 5).tolist() + [(225, 230)]])], CARB); sh.save()
    for k in 'LR':                                                             # SEALSQ on the crash structure
        s = 1 if k == 'L' else -1; sh = Sheet(f'side_{k}.tail_label_{k}', SL if k == 'L' else SR, CARB); m = s*4057; sh.dp = 2
        o = A([(0, 24), (22, 11), (22, -4), (9, -11.5), (9, 2), (0, 7), (-12, 0), (-3, -5.5), (-3, -17), (-22, -5), (-22, 11)]); i = A([(-1, 14), (-13, 7), (-13, 1), (1, 9.5), (13, 2.5), (13, -5), (17, -7.5), (17, 4.5)])
        sh.raw([o*[1, -1] + [m, -385], i[::-1]*[1, -1] + [m, -385]], WHITE); sh.word('SEALSQ', box(m-66, -351, m+66, -331), WHITE, 'demi', .06); sh.word('Quantum Security', box(m-54, -326.5, m+54, -317), WHITE, 'med', .02); sh.save()
    for k in 'LR': sh = Sheet(f'side_{k}.edge_label_{k}', SL if k == 'L' else SR, CARB); sh.dp = 2; businessolver(sh, box(2300, -94, 2512, -76) if k == 'L' else box(-2512, -94, -2300, -76), WHITE, CARB, .4); sh.save()      # on the floor edge (right side photo)
    # wheel covers: printed ring with the hotel MODO's name, in pink and blue
    for n, R in (('cover', ((157, 193), (99, 138))), ('cover_r', ((157, 191),))):
        sh = Sheet(f'side_L.{n}', (-230, -230, 460, 460), '#101014'); sh.dp = 2
        for j, (r0, r1) in enumerate(R):
            sh.o.append(f'<circle r="{(r0+r1)/2}" fill="none" stroke="#1a6cc2" stroke-width="{r1-r0}"/>')
            for r in (r0, r1): sh.o.append(f'<circle r="{r}" fill="none" stroke="#58b4f0" stroke-width="1.6"/>')
            N = 10 if j == 0 else 8
            for i in range(N):
                a = i*360/N; c = '#f0218f' if i % 2 == 0 else '#0b2a7a'; w = 23 if j == 0 else 26; h = (r1-r0)*.74; m = (r0+r1)/2; sh.word('MODO', ring(m-h/2, m+h/2, a-w/2, a+w/2), c, 'heavyi')
                f = ring(m-h*.6, m+h*.6, a+360/N/2-5, a+360/N/2+5); sh.raw([f(STAR(.42, .56, .42)), f(STAR(.85, .15, .2))], '#f0218f')
        sh.save()


def crown_bwt(sh, c, back=0):
    """Pink drop and BWT on the back of the crown, read from behind."""
    sh.put(DROP, sphere(153, 58.5-back, 9.5, 12.5), '#f07fb4'); bwt(sh, sphere(-168.5, 60-back, 24.5, 9), .1, c, c)


def helmets():
    H = (-180, -90, 360, 150); S = sphere
    def new(n, bg): s = Sheet(f'helmet_{n}', H, bg); s.dp = 2; return s
    def bell(sh, az, el): T = S(az, el, 21, 11); sh.put(([ell(.5, .5, .5)], 1), T, WHITE); sh.put(([ell(.5, .5, .47, .45)], 1), T, '#c8202c'); sh.put(([ell(.5, .5, .43, .39)], 1), T, WHITE); sh.word('BELL', S(az, el+.6, 14, 5), '#c8202c', 'heavy'); sh.word('HELMETS', S(az, el-3, 8, 1.3), BLACK, 'demi')
    def strip(sh):                                                              # black band across the top of the visor
        sh.raw([np.vstack([[(x, -24+abs(x)**2/700) for x in range(-78, 79, 6)], [(x, -13+abs(x)**2/620) for x in range(78, -79, -6)]])], BLACK); sh.put(COMP, S(-12, 18.4, 5, 5), WHITE); sh.put(traced('msc'), S(-1, 18.4, 13, 5), WHITE)
        for a in (56, -56): sh.put(traced('eni_dog'), S(a, 13, 17, 6.3), WHITE)
    # ---- Gasly: turquoise with fine darker waves and thin white panel lines
    sh = new(10, '#45cbdc'); rng = np.random.default_rng(10)
    for j in range(34):
        y0 = -88 + j*4.3; x = np.linspace(-182, 182, 90); sh.line(np.column_stack([x, y0 + 3.6*np.sin(np.radians(x*2 + j*31)) + 1.8*np.sin(np.radians(x*5 + j*57))]), '#2fb3cf', .55 + .35*(j % 3))
    for c in (1, -1):
        P = lambda L: [(c*x, y) for x, y in L]; sh.raw([A(P([(60, -14), (150, -16), (142, 2), (112, 2), (106, 12), (66, 12)]))], '#1d9ed0'); sh.line(P([(60, -14), (150, -16), (142, 2), (112, 2), (106, 12), (66, 12)]), WHITE, .7)
        sh.line(P([(52, 14), (66, 26), (150, 27), (160, 14), (178, 10)]), WHITE, .7); sh.line(P([(50, -30), (90, -36), (140, -34), (178, -28)]), WHITE, .7); sh.line(P([(92, -28), (100, -42), (115, -55), (135, -64), (160, -69), (181, -70)]), WHITE, .7); sh.line(P([(15, -23), (15, -62)]), WHITE, .45); sh.line(P([(31, -22), (31, -40), (34, -46), (40, -49), (75, -47)]), WHITE, .5)
        a = c*106; e = c*92; sh.put(DROP, S(a+10, 26, 9, 11) if c < 0 else S(a-10, 26, 9, 11), '#f07fb4', stroke=WHITE, sw=.8); bwt(sh, S(a-6 if c < 0 else a+5, 25.5, 24, 9.5), .7); sh.word('‹etoro›', S(c*122, 6, 24, 6), NAVY, 'demi')
        sh.put(CASTORE, S(c*158, -9, 10, 10), WHITE); sh.word('CASTORE', S(c*158, -16, 10, 1.8), WHITE, 'med', .05); bell(sh, c*105, -30); sh.word('SONIC', S(c*76, -31, 13, 3), NAVY, 'med', .1)
    sh.put(poly([(2, 12), (13, 0), (28, 0), (28, 80), (37, 80), (37, 100), (0, 100), (0, 80), (9, 80), (9, 24), (2, 24)], [(43, 12), (53, 0), (77, 0), (87, 12), (87, 88), (77, 100), (53, 100), (43, 88)], [(61, 21), (61, 79), (69, 79), (69, 21)]), S(0, 70, 19.5, 15.5, 180), WHITE, stroke='#f07fb4', sw=.8); sh.put(traced('eni_dog'), S(180, 83, 34, 12.8), NAVY); crown_bwt(sh, NAVY)
    for i, c in enumerate(('#2346a8', WHITE, '#d8232f')): sh.put(([A([(0, 0), (1, 0), (1, 1), (0, 1)])], 1), S(0, 48, 1.6, 3.6, 180) if i == 1 else S((-2.5 if i == 0 else 2.5), 48, 1.6, 3.6, 180), c)
    crest(sh, S(0, 31, 15.5, 14.5), '#157f9e', '#0d3a63'); moser(sh, S(0, 41.5, 18.5, 2.7), '#0d3a63', 'serifb'); strip(sh); sh.save()
    # ---- Colapinto, helmet of the American races: white, yellow side field with sky blue and navy rays, confetti on the crown
    sh = new(43, '#f3f3f1'); Y_, SK, NV = '#f2d818', '#74b9e6', '#1c2340'
    for c in (1, -1):
        P = lambda L: A([(c*x, y) for x, y in L]); sh.raw([P([(48, -16), (60, -22), (100, -27), (138, -30), (160, -32), (182, -30), (182, 2), (160, 4), (138, 12), (120, 8), (112, 20), (96, 30), (72, 28), (50, 22), (30, 26), (22, 32), (36, 36), (56, 34), (76, 42), (92, 38), (110, 40), (126, 28), (134, 16), (120, 12), (92, 10), (70, 4), (56, 0)])], Y_)
        sh.raw([P([(150, -40), (182, -44), (182, -34), (160, -33), (150, -36), (138, -38)])], Y_); sh.raw([P([(182, -34), (158, -36), (142, -31), (156, -27), (182, -27)])], SK); sh.raw([P([(182, -20), (170, -14), (176, -8), (166, 0), (182, 4)])], SK)
        sh.raw([P([(182, 2), (150, 2), (108, 4), (128, 9), (118, 13), (140, 16), (130, 22), (182, 24)])], SK); sh.raw([P([(182, 5), (152, 5), (128, 6.5), (150, 11), (182, 12)])], WHITE); sh.raw([ell(c*150, 8, 2.4)], '#d98a1f')
        sh.raw([P([(182, 16), (150, 16), (122, 18), (136, 22), (124, 28), (144, 27), (138, 36), (156, 31), (160, 40), (182, 34)])], NV); sh.raw([P([(182, 30), (166, 34), (158, 44), (150, 36), (142, 46), (182, 48)])], SK)
        sh.put(NUM['43', 'T'], S(c*146, 13, 12, 13), BLACK); sh.word('FRANCO', S(c*107, 18, 13, 3), BLACK, 'dinc', .1); sh.word('Colapinto', S(c*103, 10, 26, 10), BLACK, 'script'); sh.word('‹etoro›', S(c*92, 30, 17, 5), BLACK, 'demi')
        sh.put(DROP, S(c*96-12, 48, 9, 12), '#f07fb4'); bwt(sh, S(c*96+5, 46, 24, 11), .1, '#15151a', '#15151a'); bell(sh, c*88, -18); sh.put(CASTORE, S(c*112, -30, 11, 10), BLACK); sh.word('CASTORE', S(c*112, -37, 11, 1.8), BLACK, 'med', .05); sh.word('Claro', S(c*78, -42, 17, 6), BLACK, 'demi')
        for i, w in enumerate(('LATIN', 'SECURITIES')): sh.word(w, S(c*40+(-3 if i == 0 else 0), -43-4.5*i, 9 if i == 0 else 16, 3), NV, 'demi')
    rng = np.random.default_rng(43)
    for i in range(44):                                                        # colour flecks sit on the shoulders of the crown, the middle is plain white
        c, lat, fw = (1, -1)[i % 2], rng.uniform(27, 56), rng.uniform(-14, 50); la, f_ = math.radians(lat)*c, math.radians(fw); v = (math.cos(la)*math.sin(f_), math.sin(la), math.cos(la)*math.cos(f_)); az, el = math.degrees(math.atan2(v[1], v[0])), math.degrees(math.asin(v[2]))
        if 72 < abs(az) < 128 and el < 60: continue                             # keep the logo on the side clear
        r = rng.uniform(1.1, 1.9); T = S(az, el, 2.2*r, 1.5*r, rng.uniform(0, 180)); sh.put(([A([(0, 0), (1, .08), (.92, 1), (.08, .9)])], 1), T, ('#5fb3b8', Y_, '#3aa7b8', '#3f6fae')[i % 4])
    sh.put(([A([(0, 0), (1, 0), (1, 1), (0, 1)])], 1), S(0, 72, 32, 12, 180), NV); sh.put(NUM['43', 'T'], S(0, 72, 21, 16.5, 180), Y_); sh.word('Colapinto', S(0, 55, 22, 6.5, 180), BLACK, 'script'); sh.put(traced('eni_dog'), S(180, 78, 33, 12.3), '#e6cf1f'); crown_bwt(sh, '#1c2340', 5)
    T = S(0, -38, 15, 9); sh.put(([ell(.5, .5, .5)], 1), T, '#ffd100'); sh.put(([ell(.5, .52, .36, .24)], 1), T, WHITE); sh.put(([band(ell(.5, .5, .47), .05)], 1), T, '#0a4e94'); strip(sh); sh.save()


def config():
    plain = lambda c=CARB: {'base': c, 'views': []}
    parts = {'body': {'base': CARB}, 'airbox': {'base': BLUE, 'views': ['side_L', 'side_R', 'front']}, 'fin': {'base': CARB}, 'chassis': {'base': BLUE}, 'fw*': {'base': CARB}, 'rw[0-9]*': {'base': CARB}, 'rw_endplate_*': {'base': CARB}, 'rw_tip_*': plain(), 'board_*': {'base': CARB}, 'cover': {'base': '#101014'}, 'cover_r': {'base': '#101014'},
             'halo': {'base': CARB}, 'mirror_*': {'base': CARB}, 'headrest': {'base': BLUE}, 'fairing_L': {'base': BLUE, 'views': ['side_L']}, 'fairing_R': {'base': BLUE, 'views': ['side_R']}, 'fairing_in_*': {'base': CARB, 'views': ['top']}, 'halo_shoe': plain(PINK), 'light_plate': plain('#5d5c50'), 'tie_loop_*': plain('#c3d022'), 'dash_hood': {'base': '#050505', 'views': ['top']}, 'stalk_label_*': {'base': CARB, 'views': ['top', 'front']}, 'rw_corner_*': {'base': CARB, 'views': ['front']}, 'arm_label_*': {'base': CARB, 'views': ['top']}, 'edge_label_L': {'base': CARB, 'views': ['side_L']}, 'edge_label_R': {'base': CARB, 'views': ['side_R']}, 'tail_label_L': {'base': CARB, 'views': ['side_L']}, 'tail_label_R': {'base': CARB, 'views': ['side_R']}, 'fw_footplate_*': plain(), 'fw_diveplane_*': plain()}
    dec = [{'file': f'decal_halo_in_{k}.svg', 'at': [1545, (1 if k == 'L' else -1)*290, 780], 'dir': 'right' if k == 'L' else 'left', 'size': [710, 250], 'depth': 125, 'min_facing': .42, 'parts': ['halo']} for k in 'LR']
    lens = A([1904, 105, 1098]); dec += [{'file': 'decal_castore.svg', 'at': c, 'dir': ((lens-A(c))/np.linalg.norm(lens-A(c))).round(4).tolist(), 'size': [62*q, 31*q], 'depth': 70, 'min_facing': .08, 'parts': ['chassis', 'body']} for c, q in (([1083, 245, 652], 1.03), ([1083, -246, 654], 1.1))]
    dec += [{'file': f'decal_mouth_{k}.svg', 'at': [1150, (1 if k == 'L' else -1)*440, 450], 'dir': 'front', 'size': [440, 460], 'depth': 52, 'min_facing': .2, 'parts': ['body']} for k in 'LR']
    json.dump({'base': CARB, 'quality': 92, 'drivers': {'10': {'code': 'GAS', 'helmet_base': '#2bbbd9'}, '43': {'code': 'COL', 'helmet_base': '#f3f3f1'}}, 'parts': parts, 'bias': {'airbox': {'front': .55}, 'fw_endplate_L': {'front': .45}, 'fw_endplate_R': {'front': .45}, 'halo': {'top': 1.15, 'front': 1., 'side_L': .55, 'side_R': .55}, 'chassis': {'side_L': 1.05, 'side_R': 1.05, 'front': .8, 'top': 1.}},
               'finish': {PINK: [.27, .0], BLUE: [.24, .6], NAVY: [.3, 0], WHITE: [.35, 0], CARB: [.42, .0], '#121215': [.36, 0], '#202024': [.36, 0], '#1b1b1f': [.36, 0],  BLACK: [.42, 0], '#101014': [.4, .1], '#050505': [.85, 0]}, 'decals': dec}, open(os.path.join(OUT, 'livery.json'), 'w'), indent=1)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.endswith('.svg'): os.remove(os.path.join(OUT, f))
    for k in 'LR': side(k); fin(k); chassis_side(k); endplates(k)
    airbox_sides(); chassis_top(); body_top(); wings(); halo(); castore_decals(); small_parts(); arms(); helmets(); config(); print(len(os.listdir(OUT)), 'files in', OUT)
