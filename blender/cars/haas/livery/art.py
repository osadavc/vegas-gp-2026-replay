"""Drawing helpers of the Haas artwork: paths, sponsor marks, HAAS lettering. Used by make_livery.py and helmets.py."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, artlib as L
from shapely.ops import transform
T, M = (json.load(open(os.path.join(HERE, f))) for f in ('_traced.json', '_marks.json'))
W, K, R, BL, C, G = '#f1f2f3', '#101113', '#dc141e', '#2a86d1', '#17181a', '#aeb2b7'
SIDE = ' viewBox="%d -1200 5700 1200"'


def path(d, fill, op=1, extra=''): return f'<path fill="{fill}" fill-rule="evenodd"{f" fill-opacity=%s" % chr(34) + str(op) + chr(34) if op < 1 else ""} {extra}d="{d}"/>'
def poly(P, fill, f=lambda x, z: (x, -z), **k): return path('M' + ' '.join('%.1f,%.1f' % f(*p) for p in P) + 'Z', fill, **k)
def line(P, col=G, w=2.2, f=lambda x, z: (x, -z)): return f'<polyline fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="round" points="' + ' '.join('%.1f,%.1f' % f(*p) for p in P) + '"/>'
def dot(x, y, r=4, fill='#4a4d52'): return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}"/>'


def mark(name, x, y, w=None, h=None, rot=0, col=None, only=None, sy=1):
    """sponsor mark centred on svg (x, y); col recolours: a colour, or {layer: colour}"""
    m = M[name]; k = w/m['w'] if w else h/m['h']; dc = {'k': K, 'w': W, 'r': R, 'b': BL}; s = ''
    for q, d in m['layers'].items():
        if only and q not in only: continue
        s += path(d, (col.get(q, dc[q]) if isinstance(col, dict) else col) or dc[q])
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot}) scale({k:.4f} {k*sy:.4f}) translate({-m["w"]/2:.1f} {-m["h"]/2:.1f})">{s}</g>'


def text(s, font, x, y, w=None, h=None, rot=0, fill=K, track=0., slant=0.):
    """outlined text centred on svg (x, y), cap height h or total width w"""
    g = L.text(s, font, 1., track, slant); a, b, c, d = g.bounds; k = h if h else w/(c-a); kx = w/(c-a) if w else k; k = h or k
    p = L._path(transform(lambda u, v, z=None: ((np.asarray(u)-(a+c)/2)*kx, -(np.asarray(v)-.5)*k), g.simplify(.004)), 2); return f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot})">{path(p, fill)}</g>'


# HAAS letters, flat: read from the Las Vegas side frame, baseline levelled. u 0..1092, v 0..250 up
HA = [[(363, 511), (388, 460), (560, 428), (578, 378), (600, 326), (625, 303), (668, 290), (640, 335), (615, 395), (585, 512), (525, 518), (538, 478)], [(630, 457), (645, 408), (692, 398), (712, 345), (733, 292), (757, 274), (800, 262), (772, 310), (745, 385), (715, 490), (650, 501), (667, 450)],
      [(750, 494), (775, 420), (800, 340), (818, 290), (840, 259), (892, 241), (866, 285), (840, 350), (806, 482)], [(846, 417), (864, 360), (892, 354), (884, 308), (904, 268), (921, 234), (945, 330), (957, 385), (977, 315), (1000, 245), (1027, 211), (1082, 190), (1055, 245), (1030, 330), (990, 448), (917, 465), (900, 403)],
      [(1040, 378), (1052, 323), (1082, 314), (1072, 262), (1095, 205), (1108, 176), (1130, 280), (1148, 371), (1253, 350), (1278, 272), (1182, 293), (1166, 288), (1161, 275), (1185, 215), (1201, 172), (1213, 157), (1230, 149), (1458, 98), (1441, 125), (1262, 166), (1253, 177), (1239, 234), (1330, 213), (1345, 217), (1352, 232), (1350, 250), (1326, 332), (1310, 357), (1286, 376), (1108, 425), (1088, 363)]]
FLAT = [[(u-363, 511-(v+.147*(u-363))) for u, v in P] for P in HA]


def haas(x, y, w, h=None, rot=0, fill=K):
    k = w/1092; kh = (h or w*250/1092)/250; d = ''.join('M' + ' '.join(f'{(u-546)*k:.1f},{-(v-125)*kh:.1f}' for u, v in P) + 'Z' for P in FLAT); return f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot})">{path(d, fill)}</g>'


def gr(x, y, h, rot=0):
    """GR badge: black and red box"""
    w = h*1.02; s = f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot})">' + path(f'M{-w} {-h/2}H0V{h/2}H{-w}Z', K) + path(f'M0 {-h/2}H{w}V{h/2}H0Z', R) + text('G', 'avnh', -w*.5, 0, h=h*.68, fill=W) + text('R', 'avnh', w*.5, 0, h=h*.68, fill=W); return s + '</g>'


def save(name, view, body, note=''): open(os.path.join(HERE, name), 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view}" width="{view.split()[2]}" height="{view.split()[3]}">\n' + '\n'.join(b for b in body if b) + '\n</svg>\n')
