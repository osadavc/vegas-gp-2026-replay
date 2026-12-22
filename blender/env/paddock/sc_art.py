"""Safety car paint: one texture with five flat views (left, right, top, front, rear). Colours are the 2026 Las Vegas car (red); drawn from open logo outlines and type,
placed with a homography from a press photo of the same car (wheel circles and wheelbase as known sizes)."""
import json, math, os, re, sys
import numpy as np
from fontTools.svgLib.path import parse_path
from fontTools.pens.recordingPen import DecomposingRecordingPen
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from artkit import font, flat, text, contours, logo   # type and logo helpers
K = 430.; W, H = 2048, 2400                                   # pixels per metre
# view -> (origin px of the view's zero, axis a sign, rect). Side: a = z forward, b = y up. Top: a = z, b = x. Front and rear: a = x, b = y.
V = dict(left=dict(x=0, y=0, w=2048, h=600, a0=-2.40, b0=0.), right=dict(x=0, y=600, w=2048, h=600, a0=-2.40, b0=0.), top=dict(x=0, y=1200, w=2048, h=600, a0=-2.40, b0=0.), front=dict(x=0, y=1800, w=1000, h=600, a0=-1.16, b0=0.), rear=dict(x=1024, y=1800, w=1000, h=600, a0=-1.16, b0=0.))
json.dump(dict(k=K, size=[W, H], v=V), open(f'{HERE}/build/sc_uv.json', 'w'))
RED, BLK, WHT, GLASS, CARB = (176, 4, 18), (5, 5, 6), (236, 236, 238), (4, 5, 7), (10, 10, 11)
SS = 2; im = {k: Image.new('RGB', (v['w'] * SS, v['h'] * SS), RED) for k, v in V.items()}
def Pz(z, y): return ((z + 2.40) * K * SS, (1.395 - y) * K * SS)               # side view, nose to the right
def Pt(z, x): return ((z + 2.40) * K * SS, (600 / K / 2 - x) * K * SS)          # top view half: see below
def Pf(x, y): return ((x + 1.16) * K * SS, (1.395 - y) * K * SS)
D = {k: ImageDraw.Draw(v) for k, v in im.items()}
def poly(k, pts, c): D[k].polygon([tuple(p) for p in pts], fill=c)
# photo -> side plane
src = np.array([(881, 530), (881, 366), (881, 693), (1822, 388), (1833, 648), (1752, 520), (1903, 515)], float); dst = np.array([(1.35, .355), (1.35, .636), (1.35, .074), (-1.35, .639), (-1.35, .077), (-1.069, .358), (-1.631, .358)])
A = []; [A.extend([[x, y, 1, 0, 0, 0, -u * x, -u * y, -u], [0, 0, 0, x, y, 1, -v * x, -v * y, -v]]) for (x, y), (u, v) in zip(src, dst)]; HM = np.linalg.svd(np.array(A))[2][-1].reshape(3, 3)
def side(p): q = HM @ np.array([p[0], p[1], 1.]); return q[:2] / q[2]
WIN = [side(p) for p in ((1255, 230), (1290, 150), (1330, 112), (1375, 98), (1430, 95), (1490, 103), (1550, 125), (1610, 150), (1660, 178), (1712, 206), (1700, 221), (1640, 228), (1560, 230), (1400, 232))]
FAL = [side(p) for p in ((1730, 208), (1700, 222), (1650, 240), (1642, 262), (1650, 300), (1662, 312), (1655, 330), (1620, 352), (1603, 380), (1594, 410), (1598, 440), (1612, 425), (1640, 405), (1655, 400), (1652, 425), (1662, 430), (1690, 420), (1708, 425), (1700, 450), (1670, 455), (1655, 470), (1665, 488), (1695, 503), (1710, 480), (1725, 440), (1745, 400), (1775, 365), (1812, 350), (1800, 318), (1836, 318), (1878, 338), (1850, 298), (1800, 280), (1782, 262), (1830, 270), (1880, 300), (1845, 262), (1790, 238))]
F1 = [side(p) for p in ((1232, 345), (1322, 308))]; CS = [side(p) for p in ((1225, 520), (1567, 450))]; EM = [side(p) for p in ((1050, 338), (1125, 272))]
def deep(p, x):                                                                 # same ray, but on a surface at lateral position x instead of the wheel face (photo camera about 5.5, 1.06, 5.3)
    d = (.985 - x) / 4.5; return np.array([p[0] - d * (5.3 - p[0]), p[1] + d * (p[1] - 1.06)])
WIN = [deep(p, .86 - .80 * max(0., p[1] - .93)) for p in WIN]; FAL = [deep(p, .985 - 1.0 * max(0., p[1] - .84)) for p in FAL]
print('window', np.round(WIN, 2).tolist()); print('falcon', np.round(FAL[:6], 2).tolist()); print('F1', np.round(F1, 2).tolist(), 'CS', np.round(CS, 2).tolist(), 'emblem', np.round(EM, 2).tolist())
def crowd(img, xy, h, c=WHT, sx=1.): text(img, 'CROWDSTRIKE', 'black', h, xy, c, sx=sx)
def wing(d, x, y, s, c=WHT):                                                     # three swooshes in front of the word
    for i in range(3): d.polygon([(x + s * i * .30, y - s * (.75 - .22 * i)), (x + s * (.62 + i * .22), y + s * (.20 + .2 * i)), (x + s * (1.0 + i * .12), y + s * (.70 + .16 * i)), (x + s * (.36 + i * .24), y + s * (.12 + .2 * i))], fill=c)
def fit(img, t_, f, h, xy, wmax, c=WHT, anchor='mm'):
    L_ = ImageDraw.Draw(img).textlength(t_, font=font(f, h)); text(img, t_, f, h, xy, c, anchor, sx=min(1., wmax / L_))
def thirty(img, x, y, h, c=WHT):                                                 # "30" in three parallel lines
    d = ImageDraw.Draw(img); f = font('black', h * .62); w = h * .30
    for q, dx in (('3', -w), ('0', w)):
        for sw, col in ((.120, c), (.085, RED), (.045, c), (.012, RED)): d.text((x + dx, y), q, font=f, fill=col, anchor='mm', stroke_width=int(h * sw), stroke_fill=col)
for k in ('left', 'right'):
    poly(k, [Pz(*p) for p in WIN], GLASS); D[k].line([Pz(*p) for p in WIN + WIN[:1]], fill=BLK, width=10)
    poly(k, [Pz(*p) for p in FAL], WHT)
    poly(k, [Pz(-2.45, .40), Pz(-1.9, .40), Pz(-1.72, .28), Pz(-1.72, 0), Pz(-2.45, 0)], CARB)       # rear apron
    poly(k, [Pz(-1.0, .215), Pz(.95, .215), Pz(.95, 0), Pz(-1.0, 0)], CARB)                          # sill
    poly(k, [Pz(2.36, .20), Pz(1.72, .20), Pz(1.72, 0), Pz(2.36, 0)], CARB)
    D[k].line([Pz(*side(p)) for p in ((1195, 235), (1192, 420), (1200, 545))], fill=(70, 3, 10), width=4); D[k].line([Pz(*side(p)) for p in ((1640, 235), (1625, 420), (1570, 520), (1480, 545), (1200, 545))], fill=(70, 3, 10), width=4)
    poly(k, [Pz(*side(p)) for p in ((1100, 365), (1130, 365), (1165, 480), (1180, 545), (1150, 520))], CARB)   # vent behind the front wheel
# text runs from front to rear on the left side as on the right: the left picture is mirrored on the car, so its text is drawn mirrored back
def put(k, x0, x1, yc, draw, h=.30):
    w_, h_ = int(abs(x1 - x0) * K * SS), int(h * K * SS); layer = Image.new('RGBA', (w_, h_), (0, 0, 0, 0)); draw(layer, w_, h_)
    if k == 'left': layer = layer.transpose(Image.FLIP_LEFT_RIGHT)
    p = Pz(min(x0, x1), yc); im[k].paste(layer, (int(p[0]), int(p[1] - h_ / 2)), layer)
def dr_cs(l, w, h): d = ImageDraw.Draw(l); wing(d, 4, h * .52, h * .42); s = w * .80; tl = d.textlength('CROWDSTRIKE', font=font('black', 100)); text(l, 'CROWDSTRIKE', 'black', 100 * s / tl, (w * .135 + s / 2, h * .46), WHT)
def dr_f1(l, w, h): logo(l, 'f1', (w * .16, h * .5), h * .42, WHT); d = ImageDraw.Draw(l); d.ellipse([w * .34, h * .26, w * .46, h * .26 + w * .12], outline=WHT, width=5); text(l, 'FIA', 'black', w * .045, (w * .40, h * .26 + w * .06), WHT); fit(l, 'FIA Formula 1', 'bold', h * .19, (w * .48, h * .39), w * .5, WHT, 'lm'); fit(l, 'World Championship', 'bold', h * .19, (w * .48, h * .61), w * .5, WHT, 'lm')
def dr_30(l, w, h): thirty(l, w * .5, h * .45, h * .8)
for k in ('left', 'right'):
    put(k, CS[0][0], CS[1][0], (CS[0][1] + CS[1][1]) / 2 + .02, dr_cs, .22); f_end = side((1528, 345))[0]; put(k, F1[0][0], f_end, (F1[0][1] + F1[1][1]) / 2, dr_f1, .20); put(k, EM[0][0] + .02, EM[1][0] - .02, (EM[0][1] + EM[1][1]) / 2, dr_30, .20)
# top view: x left is up in the picture; text reads from the front, so it is turned
t = 'top'; T = lambda z, x: ((z + 2.40) * K * SS, (.6977 - x * .6977 / 1.02) * K * SS)      # half width 1.02 m squeezed to 300 px
json.dump(dict(k=K, size=[W, H], v=V, topx=.6977 / 1.02), open(f'{HERE}/build/sc_uv.json', 'w'))
def sym(pts, c): poly(t, [T(z, x) for z, x in pts] + [T(z, -x) for z, x in pts[::-1]], c)
sym([(.70, .0), (.63, .35), (.48, .55), (.22, .69), (-.09, .56), (.0, .3), (.03, 0)], GLASS)         # windscreen
sym([(-.80, 0), (-.83, .36), (-.95, .50), (-1.25, .58), (-1.75, .60), (-2.28, .64), (-2.42, .62), (-2.45, 0)], BLK)   # rear glass and black boot lid
sym([(.69, 0), (.62, .35), (.47, .55), (.24, .68), (.24, .73), (.50, .60), (.67, .38), (.75, 0)], BLK)            # cowl
M_ = np.load(f'{HERE}/build/sc_map.npz')
def mask(k, polys): m = Image.new('L', im[k].size, 0); [ImageDraw.Draw(m).polygon([tuple(p) for p in q], fill=255) for q in polys]; return m
def up(a, fill): a = np.where(np.isnan(a), fill, a); return np.asarray(Image.fromarray(a.astype(np.float32)).resize((2048 * SS, 600 * SS), Image.BICUBIC))
SX, SY = up(M_['x'], .5), up(M_['y'], .5); COL = np.arange(2048 * SS)[None].repeat(600 * SS, 0)
def carry(m_side, m_top):
    """Union of a mask drawn from the side and one drawn from above, in both views."""
    a, b = np.asarray(m_side), np.asarray(m_top); r1 = np.clip((.6977 - np.abs(SX) * .6977 / 1.02) * K * SS, 0, 600 * SS - 1).astype(int); r2 = np.clip((1.395 - SY) * K * SS, 0, 600 * SS - 1).astype(int)
    return Image.fromarray(np.maximum(a, b[r1, COL])), Image.fromarray(np.maximum(b, a[r2, COL]))
FEATH = [[T(z0, a + wd), T((z0 + z1) / 2, (a + b) / 2 + wd * .7), T(z1, b), T((z0 + z1) / 2, (a + b) / 2 - wd * .5), T(z0, a - wd)] for z0, a, z1, b, wd in ((-1.22, .70, -2.10, .50, .050), (-1.36, .79, -2.28, .56, .050), (-1.48, .88, -2.18, .68, .042))]
empty = Image.new('L', im[t].size, 0)
for col, ms, mt in ((GLASS, mask('left', [[Pz(*p) for p in WIN]]), empty), (WHT, mask('left', [[Pz(*p) for p in FAL]]), mask(t, FEATH))):
    a, b = carry(ms, mt); [im[k].paste(Image.new('RGB', im[k].size, col), (0, 0), a) for k in ('left', 'right')]
    if col == GLASS: q = np.array(b); q[300 * SS - int(.50 * .684 * K * SS):] = 0; b = Image.fromarray(q)              # not across the roof
    im[t].paste(Image.new('RGB', im[t].size, col), (0, 0), b); im[t].paste(Image.new('RGB', im[t].size, col), (0, 0), b.transpose(Image.FLIP_TOP_BOTTOM))
bz0, bz1 = [Pz(*deep(side(p), .75)) for p in ((1546, 125), (1562, 230))]; [D[k].line([bz0, bz1], fill=(20, 20, 22), width=16) for k in ('left', 'right')]
def putt(zc, w, h, draw, xc=0.):
    w_, h_ = int(w * K * SS), int(h * K * SS); l = Image.new('RGBA', (w_, h_), (0, 0, 0, 0)); draw(l, w_, h_); l = l.resize((int(w_ * .6977 / 1.02), h_), Image.LANCZOS).rotate(90, expand=True)   # read from ahead of the car
    p = T(zc, xc); im[t].paste(l, (int(p[0] - l.size[0] / 2), int(p[1] - l.size[1] / 2)), l)
putt(1.86, 1.16, .27, dr_cs); putt(1.47, .66, .42, dr_30)
putt(1.22, .78, .08, lambda l, w, h: fit(l, 'FIA Formula 1 World Championship', 'bold', h * .62, (w / 2, h / 2), w * .96)); putt(1.08, .56, .08, lambda l, w, h: text(l, 'SAFETY CAR', 'black', h * .85, (w / 2, h / 2), WHT))
def dr_amg(l, w, h):
    d = ImageDraw.Draw(l); [d.polygon([(w * (.02 + .05 * i) + h * .30, h * .16), (w * (.045 + .05 * i) + h * .30, h * .16), (w * (.045 + .05 * i), h * .84), (w * (.02 + .05 * i), h * .84)], fill=WHT) for i in range(5)]; text(l, 'AMG', 'black', h * .90, (w * .66, h * .5), WHT, sx=1.75)
putt(.075, .76, .115, dr_amg); putt(-.36, .84, .46, dr_30)
putt(-.71, .5, .09, dr_amg)
# front
f = 'front'; X = lambda px, py: ((px - 491) / 468., .575 + (1000 - py) / 468.)
def symf(k, pts, c): poly(k, [Pf(*p) for p in pts], c); poly(k, [Pf(-x, y) for x, y in pts], c)
symf(f, [(0, .628), (.30, .620), (.43, .590), (.51, .540), (.560, .470), (.60, .455), (.62, .40), (.50, .36), (0, .36)], BLK)
symf(f, [(0, .42), (.46, .42), (.52, .36), (.46, .29), (.60, .230), (.88, .182), (.99, .170), (.99, .0), (0, 0)], BLK)
symf(f, [(.915, .455), (.70, .470), (.58, .435), (.50, .36), (.47, .31), (.62, .262), (.88, .222), (.915, .24)], BLK)
symf(f, [(.955, .182), (.88, .186), (.62, .232), (.445, .305), (.462, .318), (.62, .266), (.88, .226), (.955, .232)], RED)
D[f].rounded_rectangle([*Pf(-.275, .372), *Pf(.275, .248)], 10, fill=(38, 40, 42), outline=(86, 88, 92), width=6); text(im[f], 'SAFETY CAR', 'bold', 60, Pf(0, .310), (190, 192, 194))
# rear
r = 'rear'; Pr = lambda x, y: Pf(-x, y)                                                                # seen from behind: car left is on the left
def symr(pts, c): poly(r, [Pr(*p) for p in pts], c); poly(r, [Pr(-x, y) for x, y in pts], c)
symr([(0, .96), (.63, .96), (.60, .86), (.44, .80), (0, .775)], BLK)
symr([(0, .40), (.45, .43), (.80, .47), (1.0, .43), (1.0, 0), (0, 0)], CARB); symr([(.86, .62), (.93, .63), (.955, .50), (.90, .42), (.875, .50)], CARB)
l = Image.new('RGBA', (int(.62 * K * SS), int(.15 * K * SS)), (0, 0, 0, 0)); dr_cs(l, *l.size); p = Pr(.40, .765); im[r].paste(l, (int(p[0]), int(p[1])), l)
D[r].rectangle([*Pr(.235, .585), *Pr(-.235, .455)], fill=(24, 20, 16)); D[r].rectangle([*Pr(.218, .572), *Pr(-.218, .468)], fill=(8, 8, 8)); logo(im[r], 'f1', Pr(-.36, .50), 32, WHT); D[r].ellipse([*Pr(.345, .56), *Pr(.265, .48)], outline=WHT, width=5); text(im[r], 'FIA', 'black', 24, Pr(.305, .52), WHT)
text(im[r], 'GT 63', 'bold', 40, Pr(-.36, .845), (200, 202, 206)); 
A = Image.new('RGB', (W, H), RED)
for k, v in V.items():
    q = im[k] if k != 'top' else im[k]; A.paste(q.resize((v['w'], v['h']), Image.LANCZOS), (v['x'], v['y']))
A.save(f'{HERE}/build/sc_paint.png')
