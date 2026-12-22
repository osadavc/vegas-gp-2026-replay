"""Small SVG kit: text outlined from installed fonts, smooth closed shapes, and marks traced from photos (marks.json). Units are mm in each view's SVG frame."""
import json, math, os, re
from fontTools.ttLib import TTCollection, TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'livery'); M = json.load(open(os.path.join(HERE, 'marks.json')))
S = '/System/Library/Fonts/'; FONTS = {'helv': ('HelveticaNeue.ttc', 0), 'helvm': ('HelveticaNeue.ttc', 10), 'helvb': ('HelveticaNeue.ttc', 1), 'helvcb': ('HelveticaNeue.ttc', 4), 'helvi': ('HelveticaNeue.ttc', 3), 'av': ('Avenir.ttc', 8), 'avb': ('Avenir.ttc', 0), 'avh': ('Avenir.ttc', 2),
 'anh': ('Avenir Next.ttc', 8), 'anb': ('Avenir Next.ttc', 0), 'anm': ('Avenir Next.ttc', 5), 'futb': ('Supplemental/Futura.ttc', 2), 'futm': ('Supplemental/Futura.ttc', 0), 'black': ('Supplemental/Arial Black.ttf', None), 'round': ('Supplemental/Arial Rounded Bold.ttf', None), 'clar': ('Supplemental/SuperClarendon.ttc', 5), 'times': ('Supplemental/Times New Roman.ttf', None), 'timesb': ('Supplemental/Times New Roman Bold.ttf', None), 'verd': ('Supplemental/Verdana Bold.ttf', None)}
_c = {}


def font(n):
    if n not in _c: p, i = FONTS[n]; f = TTFont(S+p) if i is None else TTCollection(S+p).fonts[i]; gs = f.getGlyphSet(); b = BoundsPen(gs); gs[f.getBestCmap()[ord('H')]].draw(b); _c[n] = (f, gs, f.getBestCmap(), b.bounds[3])
    return _c[n]


def tpath(s, f, h, w=None, skew=0, ls=0):
    """Outlined text as cubic segments, centred on x = 0, baseline y = 0."""
    m = re.search(r'translate\(([-\d.]+) 0\)" d="([^"]*)"', text(s, f, h, 0, 0, '', w, 'middle', 0, skew, ls)); return shift(m[2], float(m[1]), 0)


def segs(d): return d if isinstance(d, list) else cubics(d)
def shift(d, dx, dy, sx=1, sy=1, rot=0):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot)); return [[(c*x*sx - s*y*sy + dx, s*x*sx + c*y*sy + dy) for x, y in q] for q in segs(d)]


def text(s, f, h, x, y, fill, w=None, anchor='middle', rot=0, skew=0, ls=0, extra=''):
    """Outlined text. h = cap height, w = total width to fit (else natural), (x, y) = baseline point, rot clockwise in the picture, skew = italic degrees."""
    F, gs, cm, cap = font(f); k = h/cap; pen = SVGPathPen(gs, ntos=lambda v: f'{v:.2f}'.rstrip('0').rstrip('.')); adv = 0; items = []
    for c in s: g = cm.get(ord(c), '.notdef'); items.append((g, adv)); adv += gs[g].width*k + ls
    adv -= ls; sx = (w/adv) if w else 1; t = math.tan(math.radians(skew))
    for g, a in items: gs[g].draw(TransformPen(pen, (k*sx, 0, k*t, -k, a*sx, 0)))
    W = adv*sx; ox = {'middle': -W/2, 'start': 0, 'end': -W}[anchor]
    return f'<path transform="translate({x:.1f} {y:.1f}) rotate({rot:.2f}) translate({ox:.1f} 0)" d="{pen.getCommands()}" fill="{fill}"{extra}/>'


def smooth(pts, closed=True, t=.5):
    """Catmull-Rom through points. A point given as (x, y, 1) is a sharp corner."""
    n = len(pts); P = [p[:2] for p in pts]; C = [len(p) > 2 for p in pts]; d = f'M{P[0][0]:.1f} {P[0][1]:.1f}'
    for i in range(n if closed else n-1):
        a, b = P[i], P[(i+1) % n]; p0 = P[i-1] if (closed or i > 0) else a; p3 = P[(i+2) % n] if (closed or i < n-2) else b; L = math.dist(a, b)
        def tan(p, q, m): l = math.dist(p, q) or 1; return ((q[0]-p[0])/l*L*m, (q[1]-p[1])/l*L*m)
        ta = (0, 0) if C[i] else tan(p0, b, t*.66); tb = (0, 0) if C[(i+1) % n] else tan(a, p3, t*.66)
        d += f'C{a[0]+ta[0]:.1f} {a[1]+ta[1]:.1f} {b[0]-tb[0]:.1f} {b[1]-tb[1]:.1f} {b[0]:.1f} {b[1]:.1f}'
    return d + ('Z' if closed else '')


def shape(pts, fill, extra='', closed=True): return f'<path d="{smooth(pts, closed)}" fill="{fill}"{extra}/>'
def poly(pts, fill, extra=''): return f'<path d="M{" L".join(f"{p[0]:.1f} {p[1]:.1f}" for p in pts)}Z" fill="{fill}"{extra}/>'
def line(pts, col, w, closed=False): return f'<path d="{smooth(pts, closed)}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def mark(k, fill, tf='', extra=''): return f'<path{f" transform={chr(34)}{tf}{chr(34)}" if tf else ""} d="{M[k]}" fill="{fill}" fill-rule="evenodd"{extra}/>'
def g(items, tf='', extra=''): return f'<g{f" transform={chr(34)}{tf}{chr(34)}" if tf else ""}{extra}>' + ''.join(items) + '</g>'
def circ(x, y, r, fill, extra=''): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"{extra}/>'
def rect(x, y, w, h, fill, r=0, extra=''): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"{extra}/>'
def ell(x, y, a, b, fill, extra=''): return f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{fill}"{extra}/>'


# Visa wordmark outline, 24 x 7.5 units, bilinearly warped into four measured corners
VISA = 'M9.112 8.262L5.97 15.758H3.92L2.374 9.775c-.094-.368-.175-.503-.461-.658C1.447 8.864.677 8.627 0 8.479l.046-.217h3.3a.904.904 0 01.894.764l.817 4.338 2.018-5.102zM17.145 13.311c.008-1.979-2.736-2.088-2.717-2.972.006-.269.262-.555.822-.628a3.66 3.66 0 011.913.336l.34-1.59a5.207 5.207 0 00-1.814-.333c-1.917 0-3.266 1.02-3.278 2.479-.012 1.079.963 1.68 1.698 2.04.756.367 1.01.603 1.006.931-.005.504-.602.725-1.16.734-.975.015-1.54-.263-1.992-.473l-.351 1.642c.453.208 1.289.39 2.156.398 2.037 0 3.37-1.006 3.377-2.564M22.206 15.758H24l-1.565-7.496h-1.656a.883.883 0 00-.826.55l-2.909 6.946h2.036l.405-1.12h2.488zM20.043 13.102l1.02-2.815.588 2.815zM11.883 8.262l-1.603 7.496H8.34l1.605-7.496z'


def cubics(d):
    """Path string (M L H V C S Z A, absolute or relative) to lists of absolute cubic segments."""
    tok = re.findall(r'[MmLlHhVvCcSsZzAaQq]|-?(?:\d+\.\d+|\.\d+|\d+)', d); i = 0; out = []; x = y = 0; cur = None; cmd = None; last = None
    def num():
        nonlocal i; v = tok[i]; i += 1; return float(v)
    while i < len(tok):
        if re.match('[A-Za-z]', tok[i]): cmd = tok[i]; i += 1
        r = cmd.islower(); c = cmd.upper(); ox, oy = (x, y) if r else (0, 0)
        if c == 'Z': cur = None; x, y = sx, sy; continue
        if c == 'M': x, y = num()+ox, num()+oy; sx, sy = x, y; cur = [(x, y)]; out.append(cur); cmd = 'l' if r else 'L'; last = None; continue
        if c in 'LHV':
            nx = num()+ox if c in 'LH' else x; ny = num()+oy if c in 'LV' else y
            cur += [(x+(nx-x)/3, y+(ny-y)/3), (x+2*(nx-x)/3, y+2*(ny-y)/3), (nx, ny)]; last = None
        elif c == 'C': a = (num()+ox, num()+oy); b = (num()+ox, num()+oy); nx, ny = num()+ox, num()+oy; cur += [a, b, (nx, ny)]; last = b
        elif c == 'Q': qx, qy = num()+ox, num()+oy; nx, ny = num()+ox, num()+oy; cur += [(x+2/3*(qx-x), y+2/3*(qy-y)), (nx+2/3*(qx-nx), ny+2/3*(qy-ny)), (nx, ny)]; last = None
        elif c == 'S': a = (2*x-last[0], 2*y-last[1]) if last else (x, y); b = (num()+ox, num()+oy); nx, ny = num()+ox, num()+oy; cur += [a, b, (nx, ny)]; last = b
        elif c == 'A':
            rx, ry, ph = num(), num(), num(); fl = tok[i]; i += 1                     # flags may be glued: "01.894"
            if len(fl) > 1 and '.' not in fl: la, sw, rest = fl[0], fl[1], fl[2:]
            elif len(fl) > 1: la, sw, rest = fl[0], fl[1], fl[2:]
            else: la = fl; f2 = tok[i]; i += 1; sw, rest = f2[0], f2[1:]
            if rest: tok.insert(i, rest)
            nx, ny = num()+ox, num()+oy; dx, dy = (x-nx)/2, (y-ny)/2; R = max(rx, math.hypot(dx, dy)); h = math.sqrt(max(0, R*R-dx*dx-dy*dy)); L = math.hypot(dx, dy) or 1; sgn = -1 if la == sw else 1
            cx, cy = (x+nx)/2 + sgn*h*dy/L, (y+ny)/2 - sgn*h*dx/L; a0, a1 = math.atan2(y-cy, x-cx), math.atan2(ny-cy, nx-cx); da = a1-a0
            if sw == '1' and da < 0: da += 2*math.pi
            if sw == '0' and da > 0: da -= 2*math.pi
            q = 4/3*math.tan(da/4)*R; cur += [(x-q*math.sin(a0), y+q*math.cos(a0)), (nx+q*math.sin(a1), ny-q*math.cos(a1)), (nx, ny)]; last = None
        x, y = nx, ny
    return out


def warp(d, box, quad, fill, extra=''):
    """box = x0,y0,x1,y1 of the source; quad = where its top-left, top-right, bottom-right, bottom-left land."""
    x0, y0, x1, y1 = box; tl, tr, br, bl = quad; o = ''
    def f(p): u, v = (p[0]-x0)/(x1-x0), (p[1]-y0)/(y1-y0); return tuple((1-u)*(1-v)*tl[k] + u*(1-v)*tr[k] + u*v*br[k] + (1-u)*v*bl[k] for k in (0, 1))
    for c in cubics(d): q = [f(p) for p in c]; o += f'M{q[0][0]:.1f} {q[0][1]:.1f}' + ''.join('C' + ' '.join(f'{a:.1f} {b:.1f}' for a, b in q[i:i+3]) for i in range(1, len(q), 3)) + 'Z'
    return f'<path d="{o}" fill="{fill}" fill-rule="evenodd"{extra}/>'


def visa(cx, cy, w, h, fill, rot=0): t = f'translate({cx} {cy}) rotate({rot}) scale({w/24} {h/7.6}) translate(-12 -12)'; return f'<path transform="{t}" d="{VISA}" fill="{fill}" fill-rule="evenodd"/>'


CASH = 'M17.42 8.1l-.93.93a.5.5 0 01-.67.01 5 5 0 00-3.22-1.18c-.97 0-1.94.32-1.94 1.21 0 .9 1.04 1.2 2.24 1.65 2.1.7 3.84 1.58 3.84 3.64 0 2.24-1.74 3.78-4.58 3.95l-.26 1.2a.49.49 0 01-.48.39H9.63l-.09-.01a.5.5 0 01-.38-.59l.28-1.27a6.54 6.54 0 01-2.88-1.57v-.01a.48.48 0 010-.68l1-.97a.49.49 0 01.67 0c.91.86 2.13 1.34 3.39 1.32 1.3 0 2.17-.55 2.17-1.42 0-.87-.88-1.1-2.54-1.72-1.76-.63-3.43-1.52-3.43-3.6 0-2.42 2.01-3.6 4.39-3.71l.25-1.23a.48.48 0 01.48-.38h1.78l.1.01c.26.06.43.31.37.57l-.27 1.37c.9.3 1.75.77 2.48 1.39l.02.02c.19.2.19.5 0 .68z'
def cash(cx, cy, s, bg, fg, rot=0, sx=1): return f'<g transform="translate({cx} {cy}) rotate({rot}) scale({s/24*sx} {s/24})"><rect x="-12" y="-12" width="24" height="24" rx="5.4" fill="{bg}"/><path transform="translate(-12 -12)" d="{CASH}" fill="{fg}"/></g>'


def cashapp(x, y, h, bg, fg, txt, rot=0, gap=.55, w=None):
    """Square + 'Cash App' reading right from (x, y) = middle of the square's left edge; h = cap height."""
    s = h*1.72; return g([cash(s/2, 0, s, bg, fg), text('Cash App', 'helv', h, s+h*gap, h/2, txt, w=w, anchor='start')], f'translate({x} {y}) rotate({rot})')


def tudor_shield(cx, cy, w, col, rot=0):                                       # outline shield with the rose reduced to a cross
    p = 'M-50 -56 L-26 -46 L0 -58 L26 -46 L50 -56 L50 0 C50 34 26 52 0 64 C-26 52 -50 34 -50 0Z M-38 -38 L-38 0 C-38 25 -20 40 0 50 C20 40 38 25 38 0 L38 -38 L26 -32 L0 -44 L-26 -32Z M-7 -44 L7 -44 L7 -18 L38 -18 L38 -6 L7 -6 L7 46 L-7 46 L-7 -6 L-38 -6 L-38 -18 L-7 -18Z'
    return f'<path transform="translate({cx} {cy}) rotate({rot}) scale({w/100})" d="{p}" fill="{col}" fill-rule="nonzero"/>'


def ford(cx, cy, w, blue, white, rot=0, racing=None, sy=1):
    b = w*.36*sy; k = w/290; s = [f'<g transform="translate({cx} {cy}) rotate({rot})">', ell(0, 0, w/2, b/2, white), ell(0, 0, w/2-w*.018, b/2-w*.018, blue), f'<g transform="scale({k} {k*sy}) translate(-2690 487)">' + mark('fordL_white', white) + '</g>']
    if racing: s.append(text('RACING', 'black', w*.115, 0, b/2+w*.21, racing, w=w*.98))
    return ''.join(s) + '</g>'


def neft(cx, cy, w, col, rot=0): return g([rect(-w/2, -w*.21, w, w*.42, 'none', 0, f' stroke="{col}" stroke-width="{w*.028}"'), text('NEFT', 'helvb', w*.22, 0, w*.11, col, w=w*.8), text('VODKA', 'helvm', w*.085, 0, w*.37, col, w=w*.66, ls=w*.03)], f'translate({cx} {cy}) rotate({rot})')


def pirelli(cx, cy, w, col, rot=0):                                            # long-headed P over IRELLI
    h = w*.2; k = w/200; bar = f'M0 0 H168 A9 9 0 0 1 168 7.5 H26 V40 H0Z M200 0'
    return g([f'<path transform="scale({k}) translate(-100 -20)" d="M0 0 H200 V8 H32 C40 14 40 26 30 29 H18 V40 H0Z M18 9 V20 H22 C27 20 27 9 22 9Z" fill="{col}" fill-rule="evenodd"/>', text('IRELLI', 'helvb', h*.72, w*.105, h*.5, col, w=w*.78)], f'translate({cx} {cy}) rotate({rot})')


def octave(cx, cy, w, col, rot=0):
    h = w*.125; r = h*.36; return g([f'<g fill="none" stroke="{col}" stroke-width="{h*.16}"><ellipse cx="{-w*.44}" cy="{-r*.62}" rx="{r*1.2}" ry="{r*.62}"/><ellipse cx="{-w*.455}" cy="{r*.62}" rx="{r*1.2}" ry="{r*.62}"/></g>', text('OCTAVE', 'av', h, w*.09, h/2, col, w=w*.8)], f'translate({cx} {cy}) rotate({rot})')


def dyna(cx, cy, w, col, rot=0):
    h = w*.115; q = h*.5; return g([f'<path transform="translate({-w*.455} 0)" d="M{-q} {-q*.5} L{-q*.45} {-q} H{q*.45} L{q} {-q*.5} V{q*.5} L{q*.45} {q} H{-q*.45} L{-q} {q*.5}Z M{-q*.45} {-q*.35} V{q*.35} L{-q*.2} {q*.5} H{q*.2} L{q*.45} {q*.35} V{-q*.35} L{q*.2} {-q*.5} H{-q*.2}Z" fill="{col}" fill-rule="evenodd"/>', text('dynatrace', 'av', h, w*.06, h*.45, col, w=w*.87)], f'translate({cx} {cy}) rotate({rot})')


def introl(cx, cy, w, col, rot=0):
    h = w*.17; d = ''.join(circ(-w*.42 + (i % 3)*h*.36, -h*.5 + (i//3)*h*.36, h*.11, col) for i in range(9) if i != 4); return g([d, text('introl', 'anb', h, w*.13, h*.42, col, w=w*.7, skew=8)], f'translate({cx} {cy}) rotate({rot})')


def mobil(cx, cy, w, col, o, rot=0, peg=None, one=False):
    h = w*.27; s = [text('M', 'avh', h, -w/2, h/2, col, anchor='start', w=w*.27), f'<circle cx="{-w*.125}" cy="{h*.14}" r="{h*.27}" fill="none" stroke="{o}" stroke-width="{h*.2}"/>', text('bil', 'avh', h, w*.0, h/2, col, anchor='start', w=w*.3 if one else w*.42)]
    if one: s += [circ(w*.41, h*.1, h*.42, 'none', f' stroke="{col}" stroke-width="{h*.07}"'), text('1', 'futb', h*.5, w*.41, h*.35, o)]
    if peg: s.append(pegasus(0, h*1.55, w*.62, peg))
    return g(s, f'translate({cx} {cy}) rotate({rot})')


def pegasus(cx, cy, w, col): return f'<path transform="translate({cx} {cy}) scale({w/100})" d="M-50 6 C-38 2 -30 -4 -22 -4 C-26 -14 -38 -20 -46 -32 C-30 -28 -16 -24 -4 -10 C6 -10 14 -12 20 -20 C24 -28 32 -30 38 -28 L36 -23 L46 -18 L42 -12 L32 -13 C30 -4 24 2 20 6 L40 8 L46 18 L38 14 L20 14 C8 14 -4 10 -12 14 L-30 24 L-44 22 L-28 17 L-18 8 C-28 8 -40 12 -50 6Z" fill="{col}"/>'
def threat(cx, cy, w, col, rot=0, skew=10): return text('THREATLOCKER', 'black', w*.085, cx, cy, col, w=w, rot=rot, skew=skew)
def confluent(x, y, h, col, rot=0):                                           # (x, y) = centre of the round mark
    r = h*1.18; rays = ''.join(f'<path d="M0 0L{r*.62*math.cos(a):.2f} {r*.62*math.sin(a):.2f}" stroke="{col}" stroke-width="{h*.07:.2f}"/>' for a in [i*math.pi/6 for i in range(12)]); return g([circ(0, 0, r, 'none', f' stroke="{col}" stroke-width="{h*.12}"'), rays, text('CONFLUENT', 'anm', h, r*1.75, h/2, col, anchor='start', w=h*10.4, ls=h*.1)], f'translate({x} {y}) rotate({rot})')
def xm(cx, cy, w, col, rot=0): h = w*.115; return g([f'<path d="M{-w*.5} {-h*.5} l{h*.62} {h*.5} l{-h*.62} {h*.5}z" fill="{col}"/>', text('XMTRADING', 'black', h, w*.045, h/2, col, w=w*.89, skew=8)], f'translate({cx} {cy}) rotate({rot})')
def tricolour(x, y, L, h, rot=0): return g([rect(0, 0, L/3, h, '#0aa84f'), rect(L/3, 0, L/3, h, '#f4f5f7'), rect(2*L/3, 0, L/3, h, '#e63329')], f'translate({x} {y}) rotate({rot})')


FOUR = 'M0 0 H34 V50 H60 V0 H94 V100 H60 V76 H0Z'; ONE = 'M104 0 H138 V100 H104Z'
def num41(cx, cy, w, h, fill, out=None, ow=0, skew=12, rot=0):
    st = f' stroke="{out}" stroke-width="{2*ow*138/w:.2f}" stroke-linejoin="miter" paint-order="stroke"' if out else ''
    return f'<g transform="translate({cx} {cy}) rotate({rot}) skewX({-skew}) scale({w/138} {h/100}) translate(-69 -50)"><path d="{FOUR}{ONE}" fill="{fill}"{st}/></g>'


def save(name, vb, items, note=''):
    os.makedirs(OUT, exist_ok=True); open(os.path.join(OUT, name + '.svg'), 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">\n<!-- Racing Bulls VCARB 03, Las Vegas 2026. 1 unit = 1 mm. {note} Generated by livery_src/gen.py -->\n' + '\n'.join(i for i in items if i) + '\n</svg>\n')


def yugo(cx, cy, w, col, com=False):
    """yugo word mark: u-shaped y with a short stem, g with a small ring below. w = width of the four letters."""
    s = w/4.5; o = f'<g transform="translate({cx-w/2} {cy-s*.5}) scale({s})" fill="none" stroke="{col}" stroke-width=".23"><path d="M.12 0V.4A.38 .38 0 0 0 .88 .4V0M.5 .76V1.05M1.27 0V.5A.38 .38 0 0 0 2.03 .5V0M2.85 .12H3.38"/><circle cx="2.8" cy=".5" r=".38"/><circle cx="2.8" cy="1.27" r=".2" stroke-width=".17"/><circle cx="3.98" cy=".5" r=".38"/></g>'
    return o + (text('.com', 'round', s*1.02, cx+w/2+s*.12, cy+s*.5, col, anchor='start') if com else '')
