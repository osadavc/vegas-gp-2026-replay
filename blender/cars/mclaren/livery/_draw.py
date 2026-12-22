"""Draws the MCL40 livery, Las Vegas 2026:  uv run --with fonttools --with numpy --with pillow python blender/cars/mclaren/livery/_draw.py
Positions are mm, read from photos unrolled onto the model (research/cars/mclaren/tools/ortho.py). Las Vegas photos decide; marks they do not show come from
Qatar (Q), Abu Dhabi (A) or Sao Paulo (B) and are marked so. Lettering is turned into outlines and fitted to the measured box, because librsvg ignores textLength."""
import json, math, os
import numpy as np
from fontTools.ttLib import TTCollection, TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
HERE = os.path.dirname(os.path.abspath(__file__))
O, K, T, P, W, L = '#ff7a20', '#0b0c0f', '#1a7c9f', '#1e1168', '#f4f5f6', '#17120f'      # papaya, anthracite, teal, DP World purple, white, dark lettering
SYS, SUP = '/System/Library/Fonts/', '/System/Library/Fonts/Supplemental/'
FONTS = {'avenir': (SYS+'Avenir Next.ttc', 'Medium'), 'avenirD': (SYS+'Avenir Next.ttc', 'Demi Bold'), 'avenirB': (SYS+'Avenir Next.ttc', 'Bold'), 'avenirH': (SYS+'Avenir Next.ttc', 'Heavy'), 'helM': (SYS+'HelveticaNeue.ttc', 'Medium'),
         'helB': (SYS+'HelveticaNeue.ttc', 'Bold'), 'helL': (SYS+'HelveticaNeue.ttc', 'Light'), 'helC': (SYS+'HelveticaNeue.ttc', 'Condensed Bold'), 'helK': (SYS+'HelveticaNeue.ttc', 'Condensed Black'), 'round': (SUP+'Arial Rounded Bold.ttf', None),
         'din': (SUP+'DIN Alternate Bold.ttf', None), 'copper': (SUP+'Copperplate.ttc', 'Bold'), 'bask': (SUP+'Baskerville.ttc', 'SemiBold'), 'optima': (SYS+'Optima.ttc', 'Bold'), 'typo': (SUP+'AmericanTypewriter.ttc', 'Condensed Bold'), 'arialB': (SUP+'Arial Bold.ttf', None),
         'bodoni': (SUP+'Bodoni 72.ttc', 'Bold'), 'futura': (SUP+'Futura.ttc', 'Medium')}
_c = {}


def font(n):
    if n not in _c:
        p, st = FONTS[n]; fs = TTCollection(p).fonts if p.endswith('.ttc') else [TTFont(p)]; f = next((x for x in fs if x['name'].getDebugName(2) == st or x['name'].getDebugName(17) == st), None) if st else fs[0]
        if f is None: raise SystemExit(f'{n}: no style {st} in {[ (x["name"].getDebugName(2), x["name"].getDebugName(17)) for x in fs]}')
        _c[n] = (f.getGlyphSet(), f.getBestCmap(), f['hmtx'])
    return _c[n]


def T_(s, f, cx, cy, w, h, fill=W, rot=0, track=0, extra=''):
    """Text whose glyph box is exactly w x h, centred on (cx, cy)."""
    gs, cm, hm = font(f); x = 0; sp, bp = SVGPathPen(gs, lambda v: f'{v:.1f}'), BoundsPen(gs)
    for ch in s:
        g = cm[ord(ch)]
        for pen in (sp, bp): gs[g].draw(TransformPen(pen, (1, 0, 0, 1, x, 0)))
        x += hm[g][0]*(1+track)
    a, b, c, d = bp.bounds; sx, sy = w/(c-a), h/(d-b)
    return f'<path fill="{fill}" transform="translate({cx:.2f} {cy:.2f}) rotate({rot:.2f}) scale({sx:.5f} {-sy:.5f}) translate({-(a+c)/2:.1f} {-(b+d)/2:.1f})" d="{sp.getCommands()}" {extra}/>'


def G(tr, *c, **k): return f'<g transform="{tr}"' + ''.join(f' {a.replace("_", "-")}="{v}"' for a, v in k.items()) + '>' + ''.join(c) + '</g>'
def poly(pts, fill, **k): return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{fill}"' + ''.join(f' {a.replace("_", "-")}="{v}"' for a, v in k.items()) + '/>'
def rect(x0, y0, x1, y1, fill, r=0): return f'<rect x="{min(x0, x1):.2f}" y="{min(y0, y1):.2f}" width="{abs(x1-x0):.2f}" height="{abs(y1-y0):.2f}" rx="{r}" fill="{fill}"/>'
def circ(x, y, r, fill, **k): return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{fill}"' + ''.join(f' {a.replace("_", "-")}="{v}"' for a, v in k.items()) + '/>'


def smooth(pts, closed=False, n=10):
    p = [np.array(q, float) for q in pts]; o = []; m = len(p)
    for i in range(m if closed else m-1):
        a, b, c, d = (p[(i+j) % m] if closed else p[min(max(i+j, 0), m-1)] for j in (-1, 0, 1, 2))
        for t in np.arange(n)/n: o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return [tuple(q) for q in o] + ([] if closed else [tuple(p[-1])])


_id = [0]
def star(cx, cy, r, rot=0, ry=None, top='#e8455f', left='#f7c32e', bottom='#2fb37c', right='#3f7df6'):
    """Gemini spark: blue body, colour glows from three points."""
    _id[0] += 1; n = f's{_id[0]}'; ry = ry or r; k = .16
    d = f'M0,-1 C{k*.6},-{k*2.2} {k*2.2},-{k*.6} 1,0 C{k*2.2},{k*.6} {k*.6},{k*2.2} 0,1 C-{k*.6},{k*2.2} -{k*2.2},{k*.6} -1,0 C-{k*2.2},-{k*.6} -{k*.6},-{k*2.2} 0,-1Z'
    def rg(i, x, y, c, R): return f'<radialGradient id="{n}{i}" gradientUnits="userSpaceOnUse" cx="{x}" cy="{y}" r="{R}"><stop offset="0" stop-color="{c}"/><stop offset=".45" stop-color="{c}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
    return G(f'translate({cx:.2f} {cy:.2f}) rotate({rot}) scale({r:.2f} {ry:.2f})', '<defs>', rg(1, 0, -1, top, 1.0), rg(2, -1, 0, left, 1.0), rg(3, 0, 1, bottom, 1.0), '</defs>', f'<path d="{d}" fill="{right}"/>', *[f'<path d="{d}" fill="url(#{n}{i})"/>' for i in (3, 1, 2)])


def mc(cx, cy, r, sx=1, sy=1, rot=0, gap=1.17):
    d = r*gap/2; h = math.sqrt(r*r-d*d); return G(f'translate({cx:.2f} {cy:.2f}) rotate({rot}) scale({sx} {sy})', circ(-d, 0, r, '#e4121f'), circ(d, 0, r, '#f8a01c'), f'<path d="M0,{-h:.2f} A{r},{r} 0 0 1 0,{h:.2f} A{r},{r} 0 0 1 0,{-h:.2f}Z" fill="#fb5f12"/>')


def okx(cx, cy, w, h, fill=W, rot=0):
    """OKX as nine by three squares."""
    cells = {(0, 0), (1, 0), (2, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2)} | {(3, 0), (3, 1), (3, 2), (4, 1), (5, 0), (5, 2)} | {(6, 0), (8, 0), (7, 1), (6, 2), (8, 2)}
    c, g = w/(9+.36), w/(9+.36)*.18; r = h/3; return G(f'translate({cx:.2f} {cy:.2f}) rotate({rot}) translate({-w/2:.2f} {-h/2:.2f})', *[rect(i*c+(i//3)*g-.06*c, j*r-.03*r, (i+1)*c+(i//3)*g+.06*c, (j+1)*r+.03*r, fill) for i, j in cells])


def cisco(cx, cy, w, fill=W, rot=0, gap=1.0):
    """Bars over letters; w = width over the bars."""
    hs = [.30, .55, 1, .55, .30, .55, 1, .55, .30]; dx = w/8.3; bw = w*.034; H = w*.235; base = 0
    b = ''.join(f'<rect x="{(i-4)*dx-bw/2:.2f}" y="{-H*.42-H*h*.5 if h < 1 else -H*.92:.2f}" width="{bw:.2f}" height="{H*h:.2f}" rx="{bw/2:.2f}" fill="{fill}"/>' for i, h in enumerate(hs))
    return G(f'translate({cx:.2f} {cy:.2f}) rotate({rot})', G(f'translate(0 {-w*.04*gap:.2f})', b), T_('CISCO', 'avenirB', 0, w*.13, w*.82, w*.155, fill, track=.16))


def dell(cx, cy, w, fill=L, rot=0, tech=True):
    """DELL with the tilted E, thin 'Technologies' below. w = width of the word."""
    h = w*.29; s = w/100
    q = [T_('D', 'helB', -38*s, 0, 24*s, h, fill), G(f'rotate(-37) translate({-1.0*s:.2f} {-7.5*s:.2f})', T_('E', 'helB', -7*s, 1*s, 21*s, h*.92, fill)), T_('L', 'helB', 18.5*s, 0, 19*s, h, fill), T_('L', 'helB', 40.5*s, 0, 19*s, h, fill)]
    if tech: q.append(T_('Technologies', 'helL', 0, h*1.18, w, h*.62, fill))
    return G(f'translate({cx:.2f} {cy:.2f}) rotate({rot})', *q)


def speed(cx, cy, w, fill=O, rot=0): return G(f'translate({cx:.2f} {cy:.2f}) rotate({rot}) scale({w/100:.4f})', f'<path fill="{fill}" d="M-50,6 C-34,-10 -8,-19 20,-19 C38,-19 50,-13 50,-3 C50,9 36,18 14,20 C24,13 28,6 24,1 C18,-6 -14,-6 -50,6Z"/>')
def velo(cx, cy, w, h, fill=L, bar=True): return T_('VELO', 'avenirB', cx, cy, w, h, fill, track=.04) + (rect(cx-w*.52, cy-h*.98, cx+w*.52, cy-h*.80, W, 2) if bar else '')
def dpw(cx, cy, w, fill=W, flip=False):
    """Swirl and DP WORLD; w = full width."""
    r = w*.10; x = cx-w/2+r; a = G(f'translate({x:.2f} {cy:.2f}) scale({r/50:.4f})', f'<path d="M-50,8 C-20,40 30,34 46,-14 C40,58 -28,66 -50,8Z" fill="{fill}"/>', '<path d="M-14,-14 C-8,-44 22,-54 48,-46 C28,-38 22,-14 16,2 C6,14 -16,4 -14,-14Z" fill="#e0245e"/>', '<path d="M-52,-6 C-34,10 -12,18 10,14 C-8,30 -44,22 -52,-6Z" fill="#2fb06a"/>')
    return a + T_('DP WORLD', 'avenirB', cx+r*1.25, cy, w-2.5*r, w*.105, fill)


def digit(n, x, y, w, h, fill=L):
    """Race numerals, traced from the nose: square, chamfered, open strokes. Box (x, y, w, h)."""
    s = .165*h; a, b, c, d = x+s/2, y+s/2, x+w-s/2, y+h-s/2; m = y+h*.49; q = .10*h; st = f'fill="none" stroke="{fill}" stroke-width="{s:.2f}" stroke-linejoin="round"'
    if n == '1': return poly([(x+w*.98, y), (x+w*.98, y+h), (x+w*.66, y+h), (x+w*.66, y+h*.27), (x+w*.02, y+h*.50), (x+w*.02, y+h*.30), (x+w*.66, y)], fill)
    return f'<path {st} d="M{a:.1f},{m-s*.35:.1f} V{b+q:.1f} L{a+q:.1f},{b:.1f} H{c-q:.1f} L{c:.1f},{b+q:.1f} V{m-q*.8:.1f} L{c-q*.8:.1f},{m:.1f} H{a+s*.75:.1f}"/><path {st} d="M{c-q*.8:.1f},{m:.1f} L{c:.1f},{m+q*.8:.1f} V{d-q:.1f} L{c-q:.1f},{d:.1f} H{a+q:.1f} L{a:.1f},{d-q:.1f} V{m+s*.75:.1f}"/>'


def on(driver, *c): return f'<g data-driver="{driver}">' + ''.join(c) + '</g>'
def save(name, box, *c):
    open(os.path.join(HERE, name), 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="{" ".join(map(str, box))}">' + '\n'.join(c) + '\n</svg>\n')


BSIDE = {1: (-1300, -1200, 5700, 1200), -1: (-4400, -1200, 5700, 1200)}; BTOP = (-1300, -1000, 5700, 2000); BFR = (-1000, -1200, 2000, 1200)


def side(d):
    """d = 1: seen from the left (nose left), -1: from the right. Shapes in (x, z), text upright in both."""
    def pp(pts, fill): return poly([(d*x, -z) for x, z in pts], fill)
    def at(x): return d*x
    x0 = BSIDE[d][0]; hole = [(880, 640), (1100, 612), (1420, 612), (1420, 745), (880, 745)]                                                               # beside the cockpit the view from above decides: the teal band is measured there
    c = [f'<path fill="{K}" fill-rule="evenodd" d="M{x0},-1200 H{x0+5700} V0 H{x0} Z M' + ' L'.join(f'{d*x},{-z}' for x, z in hole) + 'Z"/>']
    # chassis and nose
    c.append(pp([(-1012, 378), (-900, 400), (-800, 425), (-700, 446), (-560, 448), (195, 447), (212, 572), (850, 572), (886, 628), (950, 638), (1054, 655), (1054, 760), (-1012, 760)], O))
    c.append(pp([(212, 572), (850, 572), (806, 520), (716, 448), (690, 428), (200, 428)], P))
    c.append(T_('RICHARD MILLE', 'copper', at(618), -608, 412, 34, L))
    c.append(dpw(-505, -500, 400) if d < 0 else dpw(452, -500, 400))
    c += [T_('#Team', 'helM', at(880)-9*1, -513, 66, 17, W), T_('Bahrain', 'helM', at(880)+4, -490, 76, 16, W)]
    c.append(T_("JACK DANIEL'S", 'typo', at(-852), -379, 214, 40, W, -20.5*d))
    # cockpit flank, headrest side, airbox leg
    wave = smooth([(2168, 886), (2110, 800), (2060, 748), (1990, 726), (1920, 705), (1860, 675), (1800, 632), (1750, 598), (1700, 582), (1620, 575)])
    c.append(pp([(1405, 742), (1345, 632), (1300, 560), (1620, 560)] + wave[::-1] + [(2168, 886), (1700, 886), (1700, 742)], O))
    c.append(cisco(at(1568), -678, 226, L))
    E = (at(1975), -812); c += [circ(*E, 44, 'none', stroke='#d8230f', stroke_width=3.5), T_('E', 'avenirD', *E, 38, 58, '#d8230f')]
    for n, nm, fl in (('1', 'NORRIS', 'gb'), ('81', 'PIASTRI', 'au')):
        x = at(1846); c.append(on(n, rect(x-62, -783, x-38, -768, '#1b2f7d'), poly([(x-62, -783), (x-59, -783), (x-38, -770), (x-38, -768), (x-41, -768), (x-62, -781)], W), rect(x-51.5, -783, x-48.5, -768, '#d11f33') if fl == 'gb' else circ(x-44, -773, 1.6, W), T_(nm, 'helB', x+8, -775, 76, 14, L)))
    # airbox
    c.append(pp([(1743, 1200), (1743, 868), (1800, 874), (2154, 884), (2196, 925), (2232, 962), (2270, 990), (2330, 1012), (2330, 1200)], T))
    c.append(T_('allwyn', 'round', at(1957), -935, 415, 112, W, track=-.05))
    # front of the sidepod
    c.append(pp(smooth([(1085, 660), (1150, 640), (1240, 628), (1330, 610), (1430, 586), (1540, 560), (1650, 535)]) + [(1590, 490), (1530, 440), (1455, 384), (1380, 425), (1300, 476), (1225, 520), (1172, 560), (1150, 600), (1085, 640)], O))
    c.append(velo(at(1424), -515, 258, 62))
    # lower flank
    c.append(okx(at(1750), -414, 278, 76)); c.append(T_('intel', 'din', at(2036), -345, 232, 88, W, track=-.02))
    c.append(pp(smooth([(2100, 214), (2205, 262), (2310, 330), (2405, 380)]) + smooth([(2405, 380), (2560, 352), (2716, 330)]) + smooth([(2716, 330), (2560, 262), (2420, 226), (2250, 214), (2100, 214)]), O))
    # engine cover
    c.append(mc(at(2292), -630, 83) if d < 0 else mc(at(2263), -629, 83))
    c.append((star(at(2682), -791, 58) + T_('Gemini', 'avenir', at(2381), -789, 420, 101, W)) if d < 0 else (star(at(2240), -797, 58) + T_('Gemini', 'avenir', at(2520), -790, 412, 101, W)))
    c.append(pp(smooth([(2990, 905), (2935, 830), (2880, 758), (2790, 728), (2700, 664), (2600, 582), (2500, 502), (2430, 452)]) + [(2600, 446), (2700, 456), (2835, 482), (3400, 500), (3400, 905)], O))
    c.append(dell(at(2998), -545, 196))
    save(f'side_{"L" if d > 0 else "R"}.svg', BSIDE[d], *c)
    save(f'side_{"L" if d > 0 else "R"}.chassis.svg', BSIDE[d], *c, pp([(1112, 0), (1112, 640), (1300, 628), (1500, 600), (4400, 600), (4400, 0)], K))   # inside the sidepod inlet the survival cell is bare carbon
    # floor board, front endplate, rear endplate, wheel ring
    s = 'L' if d > 0 else 'R'; box = BSIDE[d]
    save(f'side_{s}.board1_{s}.svg', box, rect(box[0], -1200, box[0]+5700, 0, K), T_('intel', 'din', at(934), -293, 226, 86, W, track=-.02), rect(at(700)-13, -386, at(700)+13, -374, '#e9ebee', 5))           # white bolt cover on the front corner (qa_side_R_1, br_side_R_1_race)
    save(f'side_{s}.board81_{s}.svg', box, rect(box[0], -1200, box[0]+5700, 0, K), T_('intel', 'din', at(936), -300, 240, 92, W, track=-.02), rect(at(681)-9, -373, at(681)+9, -343, '#d5d8dc', 4), rect(at(681)-5, -366, at(681)+5, -350, '#7d8288', 2))   # sensor patch on the front strip (lv_side_L_81)
    f = [rect(box[0], -1200, box[0]+5700, 0, K)]
    f.append(pp(smooth([(-478, 352), (-545, 382), (-620, 390), (-720, 374), (-800, 322), (-900, 256), (-968, 188)]) + [(-930, 180), (-700, 176), (-640, 236), (-560, 300), (-478, 340)], O))
    f += [T_('workday', 'avenirD', at(-806), -222, 205, 44, L), f'<path d="M{at(-806)-56},{-262} A60,48 0 0 1 {at(-806)+56},{-262}" fill="none" stroke="{L}" stroke-width="9"/>']
    f.append(rect(at(3300), -960, at(4100), -200, K)); f.append(pp([(3452, 960), (3452, 780), (3486, 700), (3560, 574), (3780, 604), (3802, 626), (3965, 650), (4100, 660), (4100, 960)], O))
    f += [rect(at(3971), -915, at(3999), -770, '#08090a', 2)]
    gx = at(3862) if d < 0 else at(3560); tx = at(3652) if d < 0 else at(3752)
    f += [poly([(gx+a, -846+b), (gx+a+19, -846+b-12), (gx+a+38, -846+b), (gx+a+19, -846+b+12)], L) for a, b in ((-38, -19), (0, -19), (-38, 7), (0, 7))] + [poly([(gx-19, -824), (gx, -836), (gx+19, -824), (gx, -812)], L)]
    f += [T_('Dropbox', 'helM', tx, -845, 274, 64, L), T_('groq', 'avenirB', at(3768)+10, -444, 130, 48, W), poly([(at(3768)-66, -466), (at(3768)-86, -440), (at(3768)-74, -440), (at(3768)-84, -420), (at(3768)-60, -447), (at(3768)-72, -447)], W)]
    save(f'endplates_{s}.svg', box, *f)
    # floor edge marks, seen from above and read from the car's own side (lv_side_L_1_race)
    q = 180 if d < 0 else 0; y = d*644
    save(f'top.floor_mark_{s}.svg', BTOP, rect(-1300, -1000, 4400, 1000, K), rect(1672, d*612, 1684, d*676, '#ff4a1c'), T_('KAUST', 'avenirB', 2075, y, 170, 32, W, q), *[circ(1946+a*1.0 if d > 0 else 2204-a, y+b, 7, W) for a, b in ((0, -9), (18, -9), (9, 7))], T_('GREENE', 'avenirD', 2430, y-d*8, 150, 20, W, q), T_('TWEED', 'avenirD', 2458, y+d*15, 95, 13, W, q), f'<circle cx="{2326 if d > 0 else 2534}" cy="{y}" r="17" fill="none" stroke="{W}" stroke-width="6"/>')


def rainbow(r0, r1, n=180):
    """Conic Gemini gradient of the wheel ring."""
    k = np.array([[0, 250, 160, 44], [35, 236, 70, 58], [65, 150, 80, 204], [95, 44, 98, 236], [200, 34, 112, 242], [245, 28, 164, 204], [285, 62, 194, 120], [325, 214, 208, 52], [360, 250, 160, 44]], float); o = []   # clockwise from the right, lv_side_L_81
    for i in range(n):
        a, b = math.radians(i*360/n-.35), math.radians((i+1)*360/n+.35); c = [np.interp((i+.5)*360/n, k[:, 0], k[:, j]) for j in (1, 2, 3)]; o.append(poly([(r0*math.cos(a), r0*math.sin(a)), (r1*math.cos(a), r1*math.sin(a)), (r1*math.cos(b), r1*math.sin(b)), (r0*math.cos(b), r0*math.sin(b))], '#%02x%02x%02x' % tuple(int(v) for v in c)))
    return o


def top():
    c = [rect(-1300, -1000, 4400, 1000, K)]
    R = lambda s, f, x, w, h, y=0, fill=L, rot=90, **k: T_(s, f, x, y, w, h, fill, rot, **k)              # marks on the nose read from the front
    c.append(poly([(-1046, 0), (-984, -130), (-984, -260), (852, -400), (950, -261), (1054, -197), (1000, -196), (970, -190), (942, -165), (928, -150), (842, -100), (807, -40), (807, 40), (842, 100), (928, 150), (942, 165), (970, 190), (1000, 196), (1054, 197), (950, 261), (852, 400), (-984, 260), (-984, 130)], O))
    c += [star(-1121, 0, 50, 90, 46), speed(-1240, 0, 62, O, 90)]
    c += [R('PIRELLI', 'helK', -951, 143, 24), rect(-941, -71, -934, 60, L), R('DeWALT', 'helK', -850, 162, 36), R('rubrik', 'avenirD', -724, 112, 40, 36)]
    c += [G('translate(-724 -56)', *[G(f'rotate({a*45})', rect(-5, -25, 5, -15, L, 2)) for a in range(8)]), cisco(-575, 0, 178, L, 90), R('Deloitte.', 'helB', -429, 174, 31), dell(-262, 0, 174, L, 90), R('Schneider', 'round', -146, 173, 28), R('home', 'avenir', -177, 100, 22)]
    c.append(on('81', G('translate(30 0) rotate(90)', digit('8', -110, -79, 105, 158), digit('1', 14, -79, 84, 158)))); c.append(on('1', G('translate(46 -26) rotate(90)', digit('1', -42, -83, 84, 166))))
    c += [f'<rect x="213" y="-88" width="66" height="176" fill="none" stroke="{L}" stroke-width="4"/>', R('Hilton', 'optima', 246, 146, 42), R('FOR THE STAY', 'avenirB', 196, 176, 14)]
    c += [circ(515, -112, 35, L), G('translate(515 -112) rotate(90)', rect(-15, -20, -9, 20, O), rect(9, -20, 15, 20, O), rect(-15, -8, 15, -3, O), rect(-15, 4, 15, 9, O)), R('Hedera', 'avenir', 515, 170, 38, 30)]
    q = lambda a, f, x=658, y=89, r=27: f'<path d="M{x},{y} L{x+r*math.cos(math.radians(a)):.1f},{y+r*math.sin(math.radians(a)):.1f} A{r},{r} 0 0 1 {x+r*math.cos(math.radians(a+90)):.1f},{y+r*math.sin(math.radians(a+90)):.1f}Z" fill="{f}"/>'
    c += [q(-90, '#e8d21d'), q(0, '#d6263a'), q(90, W), q(180, W), circ(658, 89, 5, K)]
    for y, q in ((-128, -64), (103, 168)): c += [T_('NTT DATA', 'avenirH', 761, y, 96, 13, L, -90), f'<circle cx="761" cy="{q}" r="9.5" fill="none" stroke="{L}" stroke-width="4"/>']
    for s in (-1, 1):
        Y = lambda pts, f: poly([(x, s*y) for x, y in pts], f)
        c.append(rect(800, 0, 1760, s*1000, K)) if False else None
        c.append(Y([(1054, 197), (950, 261), (1054, 284), (1122, 302), (1188, 316), (1248, 328), (1309, 285), (1382, 248), (1318, 257), (1259, 249), (1199, 237), (1133, 219)], T))                             # corners from the T-camera frame at 304.1 s; left and right agree within 7 mm
        c.append(Y([(1248, 328), (1290, 392), (1500, 432), (1662, 465), (1700, 426), (1800, 370), (1900, 330), (2040, 200), (2160, 150), (2160, 95), (1745, 95), (1700, 200), (1640, 262), (1382, 248), (1309, 285)], O))
        c.append(Y(smooth([(1206, 200), (1280, 222), (1352, 240), (1430, 286), (1500, 318), (1620, 318), (1680, 306), (1704, 250), (1712, 196), (1722, 120)]) + [(1722, 0), (1206, 0)], K))   # carbon deck around the cockpit opening
        c.append(Y(smooth([(1085, 560), (1140, 610), (1220, 648), (1330, 668), (1480, 676), (1655, 682)]) + [(1655, 800), (1085, 800)], O))     # edge of the sidepod
        c.append(Y([(2480, 520), (2600, 408), (2710, 300), (2790, 318), (2640, 460), (2520, 560)], O))
        c.append(G(f'translate({1085 if s > 0 else 1121} {s*371}) rotate({-121 if s > 0 else -54})', fresh(-88, 0, 11.5), T_('freshworks', 'avenirD', 0, 0, 149, 26, W)))
        c += [star(1385, s*200, 40, 90, 32), G(f'translate(1530 {s*222}) rotate({180 if s > 0 else 0})', T_('T', 'helB', -72, 0, 17, 25, W), rect(-88, -3, -83, 3, W), rect(-61, -3, -56, 3, W), T_('Mobile', 'helB', 18, 0, 118, 25, W))]
        c.append(Y([(2430, 351), (2520, 305), (2600, 260), (2640, 218), (2720, 160), (2800, 88), (2850, 0), (3400, 0), (3400, 236), (3195, 236), (2830, 246), (2690, 270), (2600, 302)], O))
        c.append(Y([(1743, 0), (1743, 170), (2150, 170), (2215, 120), (2290, 60), (2318, 0)], T))
    # near side reads forward, far side reads rearward: tops of the letters point outwards
    c += [T_('allwyn', 'round', 1144, 272, 166, 46, W, 199, track=-.05), T_('allwyn', 'round', 1167, -259, 166, 46, W, -19, track=-.05)]
    c += [T_('Gemini', 'avenir', 2400, -160, 330, 60, W, -168) if False else '']
    save('top.svg', BTOP, *c)


def fronts():
    c = [rect(-1000, -1200, 1000, 0, K), poly([(-104, -372), (-60, -376), (0, -366), (60, -376), (104, -372), (150, -447), (420, -447), (420, -760), (-420, -760), (-420, -447), (-150, -447)], O)]
    c += [poly([(s*640, -632), (s*760, -640), (s*760, -470), (s*690, -430), (s*676, -520)], O) for s in (-1, 1)] + [star(0, -338, 52, 0, 24), speed(0, -272, 64)]
    save('front.svg', BFR, *c)
    save('rear.svg', BFR, rect(-1000, -1200, 1000, 0, K), rect(-330, -905, 330, -400, O))
    # front wing from above: x, y; marks read from the front, and are not mirrored left to right
    w = [rect(-1300, -1000, 4400, 1000, K)]
    for s in (-1, 1):
        tl = (s < 0); cx, cy = -712, s*326; ang = 90 + (18 if tl else -18)                                                                # the pair follows the sweep of the flap, red first
        w.append(mc(cx, cy, 104, rot=ang)); w.append(T_("JACK DANIEL'S", 'typo', -1108 if tl else -1066, -312 if tl else 338, 366 if tl else 345, 44, W, 111.7 if tl else 68))
    w += [T_('GREENE TWEED', 'avenirD', -1172, 0, 150, 15, W, 90)]
    save('wing_front.svg', BTOP, *w)
    # rear wing: from behind (y mirrored) and from above
    ga = G('translate(0 -901)', f'<g transform="translate(-376 0)" fill="none" stroke="{W}" stroke-width="10"><path d="M70,-22 C30,-24 -10,-24 -30,-21 C-56,-16 -66,-8 -66,0 C-66,10 -52,18 -28,21 C-6,24 34,24 72,20"/><path d="M-64,-1 H48" stroke-width="8"/></g>', T_('T', 'optima', -218, 0, 138, 56, W), T_('I', 'optima', -112, 0, 34, 56, W), T_('H', 'optima', 6, 0, 150, 56, W), T_('A', 'optima', 176, 0, 168, 56, W), T_('D', 'optima', 366, 0, 160, 56, W))
    save('wing_rear.svg', BFR, rect(-1000, -1200, 1000, 0, K), ga)
    t = [rect(3300, -1000, 4100, 1000, K), rect(3457, -556, 3712, 556, O)]
    for a, b, e in ((-464, -340, -220), (458, 350, 236)): t += [T_('THE', 'helC', 3618, a, 74, 36, L, 90), T_('NEW MONEY', 'helC', 3574, b, 296, 36, L, 90), T_('APP', 'helC', 3531, e, 84, 36, L, 90)]
    t += [rect(3752, -548, 3900, 548, O)] + [okx(3828, y, 336, 116, K, 90) for y in (-282, 282)] + [rect(3754, -1000, 3764, 1000, K)]                 # one large OKX per half, over both flap elements (ad_top_81, lv_front34_1_quali)
    save('wing_rear_top.svg', BTOP, *t)
    save('rear.light_plate.svg', BFR, rect(-1000, -1200, 1000, 0, O), on('81', rect(-1000, -1200, 1000, 0, '#d9ec1c')))                       # Piastri's is yellow-green (lv_side_L_81, ad_rear_81), Norris's orange (br_rear34)
    save('top.dash_hood.svg', BTOP, rect(-1300, -1000, 4400, 1000, K), *[G(f'translate({850 if s > 0 else 848} {s*76}) rotate({-90-s*18})', *[poly([(-49+a, b), (-43+a, b-4), (-37+a, b), (-43+a, b+4)], W) for a, b in ((-6, -4), (6, -4), (-6, 4), (6, 4))], T_('Dropbox', 'helM', 10, 0, 74, 18, W)) for s in (-1, 1)])
    for s, d in (('L', 1), ('R', -1)):
        house = lambda x: G(f'translate({x} {d*836})', f'<path d="M-17,12 L-17,-4 L0,-16 L17,-4 L17,12 L8,12" fill="none" stroke="{W}" stroke-width="5"/>')
        word = G(f'translate({-617 if d > 0 else -680} {d*836}) rotate({0 if d > 0 else 180})', T_('McLAREN', 'avenirB', 0, -13, 92, 9, '#ff5a1c'), T_('RACING', 'avenirB', -8, 1, 76, 10, W), T_('CLUB', 'avenirB', -18, 15, 56, 10, W))
        save(f'top.fw_footplate_{s}.svg', BTOP, rect(-1300, -1000, 4400, 1000, K), house(-705 if d > 0 else -590), word)                         # McLaren Racing Club (lv_overhead_race_flaps_open)
        save(f'top.mirror_blade_{s}.svg', BTOP, rect(-1300, -1000, 4400, 1000, K), T_('FxPro', 'bask', 976, d*274, 110, 33, W, -90))
        save(f'front.mirror_{s}.svg', BFR, rect(-1000, -1200, 1000, 0, K), rect(d*492, -1200, d*760, 0, T), T_('allwyn', 'round', d*572, -722, 122, 34, W, track=-.05), rect(d*640, -738, d*672, -706, K, 6), rect(d*645, -733, d*667, -711, '#cfd6da', 5))
        save(f'top.mirror_{s}.svg', BTOP, rect(-1300, -1000, 4400, 1000, K), okx(989, d*585, 144, 60, W, -90-d*15))
        save(f'side_{s}.cover.svg', (-260, -260, 520, 520), rect(-260, -260, 260, 260, K), *rainbow(157, 206), circ(0, 0, 88, '#c9e813'), circ(0, 0, 62, K))


def fresh(x, y, r):
    """Freshworks spot: a colour wheel, red over green with blue on the right (T-camera frame at 319.1 s)."""
    return ''.join(f'<path d="M{x},{y} L{x+r*math.cos(a):.2f},{y+r*math.sin(a):.2f} A{r},{r} 0 0 1 {x+r*math.cos(b):.2f},{y+r*math.sin(b):.2f}Z" fill="{f}"/>' for a, b, f in ((math.radians(q-1), math.radians(q+61), c) for q, c in ((-150, '#f0803a'), (-90, '#e8455f'), (-30, '#c04fb0'), (30, '#4a7df0'), (90, '#35b25a'), (150, '#d8cf3a'))))


def decals():
    D = []
    def dec(name, w, h, *c, **k): save(f'decal_{name}.svg', (-w/2, -h/2, w, h), *c); D.append(dict(dict(file=f'decal_{name}.svg', size=[w, h], parts=['halo']), **k))
    # positions read on the halo surface from ad_top_81; the Las Vegas names and order from video_tcam_1 and video_tcam_81
    dec('mc', 118, 66, mc(0, 0, 32), at=[905, 0, 858], dir=[-.8, 0, .6], up=[.6, 0, .8])
    for s, n in ((1, 'l'), (-1, 'r')):
        dec(f'abbvie_{n}', 104, 36, T_('abbvie', 'avenir', 0, 0, 90, 26, W), at=[1108, s*216, 862], dir=[-.8, s*.6, .1])
        dec(f'okta_{n}', 124, 34, f'<circle cx="-42" cy="0" r="8.5" fill="none" stroke="{W}" stroke-width="5.5"/>', T_('okta', 'avenirD', 14, 0, 74, 25, W), at=[1552, s*320, 770], dir=[.1, s*.85, .5], up=[-.13, 0, 1])
        dec(f'iron_{n}', 160, 22, poly([(-76, 6), (-69, -6), (-62, 6)], W), T_('IRON MOUNTAIN', 'avenirB', 10, 0, 134, 12, W), at=[1327, s*318, 818], dir=[0, s, .2], up=[.18, 0, 1])
        dec(f'drop_{n}', 150, 44, f'<path transform="scale({-s} 1)" d="M-46,2 C-46,-12 -34,-17 -20,-16 C0,-15 18,-9 34,-6 L72,-5 L72,-2 L34,-1 C22,2 10,14 -14,17 C-34,18 -46,14 -46,2Z" fill="{O}"/>', at=[3250+281, s*24, 968], dir=[0, s, .1], up=[-.12, 0, 1], parts=['rw_actuator'], depth=26)   # the drop on the flank of the flap actuator (br_side_R_1_race, qa_side_R_1, br_side_L_81)
    pl = dict(parts=['halo_plate'])
    dec('dpw', 300, 150, f'<defs><linearGradient id="g"><stop offset="0" stop-color="{P}"/><stop offset=".86" stop-color="{P}"/><stop offset="1" stop-color="{P}" stop-opacity="0"/></linearGradient></defs><path d="M-96,14 C-112,6 -118,-16 -100,-70 H150 L112,14 Z" fill="url(#g)"/>', dpw(0, 0, 155), at=[1118, 151, 881], dir=[.2, 0, 1], up=[-.83, .557, 0], **pl)
    dec('gemini', 130, 34, star(-41, 0, 11.5), T_('Gemini', 'avenir', 14, 0, 80, 18, W), at=[1111, -143, 884], dir=[.2, 0, 1], up=[-.82, -.566, 0], **pl)
    dec('deloitte', 134, 32, T_('Deloitte', 'helB', -4, 0, 100, 22, W), circ(51, 8.4, 2.9, W), at=[1216, 224, 842], dir=[.48, -.86, .18], up=[-.03, .19, .98]); dec('airwallex', 150, 30, T_('Airwallex', 'avenirD', 13, 0, 78, 19, W), poly([(-49, 8), (-41, -8), (-37, 2), (-31, -8), (-35, 8), (-40, -1)], W), at=[1348, 264, 825], dir=[.22, -.65, .73], up=[-.04, .74, .67])
    dec('cisco', 116, 32, T_('CISCO', 'avenirB', 0, 0, 84, 21, '#8f9296', track=.16), at=[1204, -216, 839], dir=[.51, .86, .07], up=[.07, -.12, .99]); dec('ecolab', 126, 34, T_('ECOLAB', 'helB', 0, 0, 91, 23, '#cdd0c8'), at=[1336, -258, 823], dir=[.21, .75, .62], up=[-.1, -.62, .78])
    dec('velo', 146, 22, rect(-70, -9.5, 70, 9.5, '#8a8d91', 1), rect(-68.8, -8.3, -28.2, 8.3, K), rect(-27, -8.3, 68.8, 8.3, K), rect(-65.5, -5.2, -31, 5.2, W), T_('VELO', 'avenirB', -48, .4, 29, 6.4, K), T_('VELO.COM', 'avenirB', 21, 0, 86, 11.5, W), at=[1088, 7, 858], dir=[.98, 0, .2], up=[-.2, 0, .98])
    return D


if __name__ == '__main__':
    for d in (1, -1): side(d)
    top(); fronts()
    json.dump({'base': K, 'drivers': {'1': {'code': 'NOR'}, '81': {'code': 'PIA'}},
               'parts': {'chassis': {'general': True}, 'headrest': {'base': K, 'views': []}, 'cover': {'base': K}, 'mirror_blade_*': {'base': K}, 'dash_hood': {'base': K}, 'hub_ring': {'base': '#d3f01e', 'views': []}, 'light_plate': {'base': O}, 'rw_actuator': {'base': K, 'views': []}, 'cockpit_lip': {'base': K, 'views': []}, 'halo': {'base': K, 'views': []}, 'halo_plate': {'base': K, 'views': []}, 'deck_*': {'base': K, 'views': ['top']}, 'board81_red_*': {'base': '#c8161c', 'views': []}, 'board1_*': {'base': K}, 'board81_?': {'base': K}, 'mirror_*': {'base': K}, 'fw_footplate_*': {'base': K}, 'fw_diveplane_*': {'base': K, 'views': []}, 'board_*': {'base': K}, '*endplate_*': {'base': K}, 'rw_tip_*': {'base': K, 'views': []}, 'inlet_lip_*': {'base': K, 'views': []}, 'rw1': {'base': K}, 'rw2': {'base': K}},
               'finish': {K: [.36, 0], O: [.30, .08], T: [.30, .05], P: [.32, .05]}, 'decals': decals()}, open(os.path.join(HERE, 'livery.json'), 'w'), indent=1)
    print('livery written')
