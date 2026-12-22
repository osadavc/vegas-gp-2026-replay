"""Vector marks for the SF-26 livery. Everything becomes polygons, so no font is needed when the artwork is rasterised.
Traced shapes (marks/traced.json) come from the reference photos in research/cars/ferrari/photos; plain words use the closest installed font.
A logo function returns SVG for a mark centred on 0,0 and 1 unit wide; put() places it."""
import json, math, os
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTCollection, TTFont
HERE = os.path.dirname(os.path.abspath(__file__)); TR = json.load(open(os.path.join(HERE, 'marks', 'traced.json')))
S, U = '/System/Library/Fonts/', '/System/Library/Fonts/Supplemental/'
FONTS = {'heavy': (S+'Avenir Next.ttc', 8), 'bold': (S+'Avenir Next.ttc', 0), 'demi': (S+'Avenir Next.ttc', 2), 'medium': (S+'Avenir Next.ttc', 5), 'reg': (S+'Avenir Next.ttc', 7), 'boldit': (S+'Avenir Next.ttc', 1), 'hel': (S+'HelveticaNeue.ttc', 1), 'helm': (S+'HelveticaNeue.ttc', 10),
         'helit': (S+'HelveticaNeue.ttc', 3), 'cond': (S+'HelveticaNeue.ttc', 9), 'gill': (U+'GillSans.ttc', 4), 'copper': (U+'Copperplate.ttc', 2), 'slab': (U+'Rockwell.ttc', 2), 'futura': (U+'Futura.ttc', 2), 'futmed': (U+'Futura.ttc', 0), 'fcond': (U+'Futura.ttc', 4), 'black': (U+'Arial Black.ttf', None),
         'round': (U+'Arial Rounded Bold.ttf', None), 'avheavy': (S+'Avenir.ttc', 4), 'avmed': (S+'Avenir.ttc', 8), 'script': (U+'Brush Script.ttf', None), 'verd': (U+'Verdana Bold.ttf', None)}
_f, _n = {}, [0]


class Flat(BasePen):
    """Glyph outline as polygons."""
    def __init__(s, gs): super().__init__(gs); s.polys = []
    def _moveTo(s, p): s.polys.append([p])
    def _lineTo(s, p): s.polys[-1].append(p)
    def _curveToOne(s, a, b, c):
        o = s.polys[-1][-1]
        for i in range(1, 9): t = i/8; q = 1-t; s.polys[-1].append(tuple(q**3*o[k]+3*q*q*t*a[k]+3*q*t*t*b[k]+t**3*c[k] for k in (0, 1)))


def norm(P):
    xs = [p[0] for q in P for p in q]; ys = [p[1] for q in P for p in q]; a, b, c, d = min(xs), min(ys), max(xs), max(ys); w = c-a; return [[((x-a)/w-.5, (y-(b+d)/2)/w) for x, y in q] for q in P]


def text(s, font='bold', track=0, sx=1):
    """Word as polygons, 1 wide, centred. track: extra spacing in em; sx: horizontal stretch before scaling."""
    if font not in _f: p, i = FONTS[font]; _f[font] = TTFont(p) if i is None else TTCollection(p).fonts[i]
    f = _f[font]; gs, cm, up = f.getGlyphSet(), f.getBestCmap(), f['head'].unitsPerEm; x, P = 0, []
    for ch in s:
        g = gs[cm[ord(ch)]]; pen = Flat(gs); g.draw(pen); P += [[((x+a)*sx, -b) for a, b in q] for q in pen.polys if len(q) > 2]; x += g.width + track*up
    return norm(P)


def traced(name, shear=0):
    t = TR[name]; a = t['aspect']; P = [[tuple(map(float, p.split())) for p in q.strip('Z').split('L')] for q in t['d'].split('M') if q]; return norm([[(x*a, y+shear*x*a) for x, y in q] for q in P])


def area(q): return abs(sum(q[i][0]*q[i-1][1]-q[i-1][0]*q[i][1] for i in range(len(q))))/2
def clean(P, k=.0009, keep=lambda x, y: True): return norm([q for q in P if area(q) > k and keep(sum(p[0] for p in q)/len(q), sum(p[1] for p in q)/len(q))])
def height(P): ys = [p[1] for q in P for p in q]; return max(ys)-min(ys)
def move(P, dx=0, dy=0, k=1, ky=None, rot=0):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot)); ky = k if ky is None else ky; return [[(x*k*c-y*ky*s+dx, x*k*s+y*ky*c+dy) for x, y in q] for q in P]
def path(P, fill, stroke=None, sw=0, extra=''):
    d = ''.join('M' + 'L'.join(f'{x:.4g} {y:.4g}' for x, y in q) + 'Z' for q in P); o = f'<path d="{d}" fill="{stroke}" stroke="{stroke}" stroke-width="{sw:.4g}" stroke-linejoin="round" {extra}/>' if stroke else ''
    return o + f'<path d="{d}" fill="{fill}" fill-rule="nonzero" {extra}/>' if fill else o
def eo(P, fill): d = ''.join('M' + 'L'.join(f'{x:.4g} {y:.4g}' for x, y in q) + 'Z' for q in P); return f'<path d="{d}" fill="{fill}" fill-rule="evenodd"/>'
def put(svg, x, y, w, rot=0, h=1, skew=0, attr=''): return f'<g {attr} transform="translate({x:.5g} {y:.5g}) rotate({rot:.4g}) skewX({skew:.4g}) scale({w:.5g} {w*h:.5g})">{svg}</g>'   # h: extra vertical squash
def word(s, font, fill, **k): return path(text(s, font, **k), fill)
def cid(): _n[0] += 1; return f'c{_n[0]}'


def hp(bg='#1F4FCB', fg='#FFFFFF', ring=None):
    k, i = .37, cid()
    def slab(u0, u1, y0, y1, r=0):                                             # slanted bar in the letters' own axes
        q = [(u0, y0), (u1-r, y0), *[(u1-r+r*math.sin(t), y0+r-r*math.cos(t)) for t in (.3, .6, .9, 1.2)], (u1, y0+r), (u1, y1)] if r else [(u0, y0), (u1, y0), (u1, y1)]; q += [(u0, y1)]; return [(u-k*y, y) for u, y in q]
    o = -.037; L = [slab(-.33+o, -.215+o, -.62, .25), slab(-.33+o, 0+o, -.25, -.12, .1), slab(-.115+o, 0+o, -.15, .25), slab(.075+o, .19+o, -.25, .62), slab(.075+o, .405+o, -.25, -.12, .1), slab(.29+o, .405+o, -.15, .17), slab(.075+o, .405+o, .165, .25)]
    rim = f'<circle r=".5" fill="{ring}"/>' if ring else ''
    return f'<clipPath id="{i}"><circle r=".5"/></clipPath>{rim}<g{" transform=%sscale(.93)%s" % (chr(34), chr(34)) if ring else ""}><circle r=".5" fill="{bg}"/><g clip-path="url(#{i})">{"".join(path([q], fg) for q in L)}</g></g>'


def shell(outline='#FFFFFF', red='#DA1A17', yellow='#FFD21F', rim=.036):
    R = [(0, -.462), (.1, -.452), (.2, -.42), (.3, -.36), (.385, -.275), (.445, -.17), (.485, -.05), (.497, .06), (.49, .15), (.465, .178), (.335, .262), (.317, .295), (.29, .44), (.1, .44), (.06, .452), (0, .462)]
    O = [*R, *[(-x, y) for x, y in R[::-1]][1:-1]]; Y = [(x*.80, y*.80-.002) for x, y in O]; hub = (0, .33); rays = []
    for a in range(-4, 4):
        t = math.radians((a+.5)*19.5); dx, dy = math.sin(t), -math.cos(t); n = (math.cos(t)*.017, math.sin(t)*.017); e = .86; rays.append([(hub[0]+dx*.10, hub[1]+dy*.10), (hub[0]+dx*e+n[0], hub[1]+dy*e+n[1]), (hub[0]+dx*e-n[0], hub[1]+dy*e-n[1])])
    i = cid(); return f'<clipPath id="{i}"><path d="M{"L".join(f"{x:.4g} {y:.4g}" for x, y in Y)}Z"/></clipPath>' + path([O], red, outline, rim*2) + path([Y], yellow) + f'<g clip-path="url(#{i})">{path(rays, red)}</g>'


def shield(edge='#1a1408'):
    q = lambda x, y: ((x-263.5)/403, (y-331)/403)
    left = [(62, 100), (64, 160), (70, 235), (82, 310), (102, 385), (133, 455), (172, 520), (220, 572), (273, 606)]; right = [(465, 93), (465, 160), (463, 235), (452, 310), (430, 385), (400, 455), (362, 515), (318, 566), (273, 606)]
    O = [q(*p) for p in left] + [q(*p) for p in right[::-1][1:]] + [q(262, 56)]; band = lambda a, b: [q(62, 100+a), q(262, 56+a), q(465, 93+a), q(465, 93+b), q(262, 56+b), q(62, 100+b)]
    i = cid(); b = TR['horse']['box']; X = lambda t: 100.6+t*321.9; Y = lambda t: 107+t*422; w = X(b[2])-X(b[0]); H = move(traced('horse'), *q((X(b[0])+X(b[2]))/2, (Y(b[1])+Y(b[3]))/2), k=w/403)
    return f'<clipPath id="{i}"><path d="M{"L".join(f"{x:.4g} {y:.4g}" for x, y in O)}Z"/></clipPath><g clip-path="url(#{i})">{path([O], "#FFD90F")}{path([band(0, 16)], "#1E9E4A")}{path([band(15, 28)], "#FFFFFF")}{path([band(27, 50)], "#E3261D")}{path([band(50, 54)], edge)}</g>{path([O], None, None)}<path d="M{"L".join(f"{x:.4g} {y:.4g}" for x, y in O)}Z" fill="none" stroke="{edge}" stroke-width=".008"/>' + eo(H, '#120d06')


def ibm(fill='#FFFFFF', n=8):
    P = text('IBM', 'slab', track=.03, sx=1.18); h = height(P); i = cid(); st = h/(n*2-1); bars = ''.join(f'<rect x="-.6" y="{-h/2+2*k*st:.5g}" width="1.2" height="{st*1.12:.5g}"/>' for k in range(n)); return f'<clipPath id="{i}">{bars}</clipPath><g clip-path="url(#{i})">{path(P, fill)}</g>'


def unicredit(txt='#141414', outline='#FFFFFF', red='#E2231A', sw=.034):
    T = move(traced('uc_side', shear=.022), .128, 0, .744); r = .112; cx = -.388
    em = lambda R, c: f'<circle cx="{cx}" cy="0" r="{R}" fill="{c}"/>'
    arrow = [[(cx-.085, .082), (cx-.012, -.012), (cx-.05, -.018), (cx+.062, -.085), (cx+.045, -.05), (cx-.075, .092)]]
    return (em(r+sw/2+.004, outline) + path(T, None, outline, sw*1.5) if outline else '') + em(r-.006, red) + path(arrow, '#FFFFFF') + path(T, txt)


def unicredit_stack(txt='#141414', outline='#FFFFFF', red='#E2231A'):
    T = move(traced('unicredit_txt'), 0, .17); r = .225; cy = -.165
    A = [[(-.17, cy+.16), (-.02, cy-.02), (-.10, cy-.035), (.125, cy-.17), (.09, cy-.10), (-.155, cy+.18)]]
    return f'<circle cy="{cy}" r="{r}" fill="{outline}"/>' + path(T, None, outline, .055) + f'<circle cy="{cy}" r="{r-.022}" fill="{red}"/>' + path(A, '#FFFFFF') + path(T, txt)


def pennzoil():
    return ('<ellipse rx=".5" ry=".255" fill="#FFE100"/>' + path([[(-.10, -.10), (-.085, -.135), (-.045, -.15), (-.055, -.205), (.045, -.215), (.04, -.16), (.085, -.15), (.105, -.115)]], '#E8401C') + path([[(-.215, .12), (.075, .085), (.105, .06), (.15, .055), (.175, .125), (.05, .155), (-.02, .16), (-.03, .205), (.0, .215), (-.05, .22)], ], '#E8401C')
            + path(move(text('PENNZOIL', 'cond', sx=1.25, track=.03), 0, .005, .74, rot=-5), '#111111'))


def peroni(fill='#FFFFFF', pct=True, spread=0):
    P = move(text('Peroni', 'copper', track=.01), 0, -.10); N = move(text('NASTRO AZZURRO', 'demi', track=.12), 0, .075, .94); Z = move(text('0.0', 'copper'), -.02, .195, .27) + move(text('%', 'demi'), .165, .16, .07)
    return path(P, fill) + path(N, fill) + (path(Z, fill) if pct else '')


def shellword(fill='#FFFFFF', gap=.02):                                        # pecten + V-Power
    return put(shell(rim=.02), -.42, 0, .165) + path(move(text('V-Power', 'bold'), .095, 0, .81), fill)
def fia(fill='#E9E9E9'):
    return f'<circle r=".47" fill="none" stroke="{fill}" stroke-width=".05"/>' + ''.join(f'<ellipse rx="{r}" ry=".45" fill="none" stroke="{fill}" stroke-width=".018"/>' for r in (.14, .3)) + ''.join(f'<path d="M-.44 {y}H.44" stroke="{fill}" stroke-width=".018"/>' for y in (-.26, .26)) + path(move(text('FIA', 'futura'), 0, 0, .86), fill, '#141416', .07)
def perplexity(fill='#1c2a2b'):
    L = [[(-.09, -.14), (.0, -.05), (.09, -.14)], [(-.09, .13), (0, .03), (.09, .13)], [(0, -.17), (0, .17)], [(-.09, -.14), (-.09, -.05)], [(.09, -.14), (.09, -.05)], [(-.13, .06), (-.13, -.05), (.13, -.05), (.13, .06)], [(-.13, .06), (-.09, .06), (-.09, .13)], [(.13, .06), (.09, .06), (.09, .13)], [(0, -.05), (-.09, .04)], [(0, -.05), (.09, .04)]]
    ic = ''.join(f'<path d="M{"L".join(f"{x} {y}" for x, y in l)}" fill="none" stroke="{fill}" stroke-width=".018"/>' for l in L); return put(ic, 0, -.19, 1.05) + path(move(text('perplexity', 'medium'), 0, .1), fill)
def perplexity_polys():
    L = [[(-.09, -.14), (.0, -.05), (.09, -.14)], [(-.09, .13), (0, .03), (.09, .13)], [(0, -.17), (0, .17)], [(-.09, -.14), (-.09, -.05)], [(.09, -.14), (.09, -.05)], [(-.13, .06), (-.13, -.05), (.13, -.05), (.13, .06)], [(-.13, .06), (-.09, .06), (-.09, .13)], [(.13, .06), (.09, .06), (.09, .13)], [(0, -.05), (-.09, .04)], [(0, -.05), (.09, .04)]]; Q = []
    for l in L:
        for (a, b), (c, d) in zip(l, l[1:]): n = math.hypot(c-a, d-b); u, v = -(d-b)/n*.009, (c-a)/n*.009; Q.append([(a+u, b+v), (c+u, d+v), (c-u, d-v), (a-u, b-v)])
    return move(Q, 0, -.19, 1.05) + move(text('perplexity', 'medium'), 0, .1)
def genesys(f='#FFFFFF'): return path(traced('genesys'), f)
def zyn(f='#FFFFFF'): return path(text('ZYN', 'heavy', track=-.005, sx=1.12), f)
def bingx(f='#FFFFFF'): return path(text('BingX', 'verd', track=-.03), f)
def bitdef(f='#FFFFFF'): return path(text('Bitdefender', 'gill', track=.01), f)
def rmille(f='#FFFFFF'): return path(text('RICHARD MILLE', 'hel', track=.03, sx=1.12), f)
def ambipar(f='#FFFFFF'):                                                        # rounded word and the diamond with a small a
    g = move(text('a', 'round'), 0, 0, .052); return path(move(text('ambipar', 'round', track=.015), -.04, 0, .92), f) + f'<path d="M.5 -.135L.545 -.09L.5 -.045L.455 -.09Z" fill="none" stroke="{f}" stroke-width=".011" stroke-linejoin="round"/>' + path(move(g, .5, -.09), f)
def badge():                                                                    # switches on the left of the front deck: red and yellow disc, two round buttons
    return '<circle r=".5" fill="#C81D24"/><path d="M-.47 .16A.5 .5 0 0 0 .43 .26L.1 -.02L-.3 -.06Z" fill="#F4C81E"/><path d="M.14 -.3H.2V-.22H.28V-.16H.2V-.08H.14V-.16H.06V-.22H.14Z" fill="#F6F6F4"/><circle cx="-.14" cy="-.2" r=".17" fill="#17181A"/><circle cx="-.14" cy="-.2" r=".09" fill="#8E9094"/><circle cx=".2" cy=".2" r=".17" fill="#17181A"/><circle cx=".2" cy=".2" r=".09" fill="#6E3336"/>' + path(move(text('N', 'heavy'), -.22, .24, .17), '#17171A')
def ceva_word(f='#141414'): return path([p for p in move(text('CEVA', 'medium', sx=1.15))], f)
def dxc(f='#FFFFFF'):
    h, t = .155, .034; s = f'fill="none" stroke="{f}" stroke-width="{t}"'
    return f'<path d="M-.5 {-h/2}H-.27A{h/2} {h/2} 0 0 1 -.27 {h/2}H-.5M.5 {-h/2}H.27A{h/2} {h/2} 0 0 0 .27 {h/2}H.5M-.155 {-h/2}C-.05 {-h/2} -.04 0 0 0S.05 {h/2} .155 {h/2}M-.155 {h/2}C-.05 {h/2} -.04 0 0 0S.05 {-h/2} .155 {-h/2}" {s}/>'
def flag_uk(): i = cid(); return f'<clipPath id="{i}"><rect x="-.5" y="-.3" width="1" height=".6"/></clipPath><g clip-path="url(#{i})">' + '<rect x="-.5" y="-.3" width="1" height=".6" fill="#1a2f7a"/><path d="M-.5 -.3L.5 .3M-.5 .3L.5 -.3" stroke="#fff" stroke-width=".12"/><path d="M-.5 -.3L.5 .3M-.5 .3L.5 -.3" stroke="#d0202e" stroke-width=".05"/><path d="M0 -.3V.3M-.5 0H.5" stroke="#fff" stroke-width=".2"/><path d="M0 -.3V.3M-.5 0H.5" stroke="#d0202e" stroke-width=".11"/></g>'
def flag_mc(): return '<rect x="-.5" y="-.3" width="1" height=".3" fill="#d0202e"/><rect x="-.5" y="0" width="1" height=".3" fill="#fff"/>'
def tricolore(w, h, rev=False): c = ['#1E9E4A', '#F4F4F4', '#E3261D']; c = c[::-1] if rev else c; return ''.join(f'<rect x="{-w/2+i*w/3:.5g}" y="{-h/2:.5g}" width="{w/3+.3:.5g}" height="{h}" fill="{k}"/>' for i, k in enumerate(c))
def puma(f='#FFFFFF'): return path(clean(traced('puma'), .004), f)
def cevalog(f='#FFFFFF'): return path(clean(traced('ceva', shear=.168), .00025), f)
def omr(f='#FFFFFF'):                                                            # ring with triangle, three slanted bars, R
    q = lambda x: f'<path d="M{x-.012} .205L{x+.004} -.205H{x+.072}L{x+.056} .205Z" fill="{f}"/>'
    return eo(clean(traced('omr', shear=-.06), .0002), f) + '<path d="M-.085 .24L-.07 -.24H.205L.19 .24Z" fill="#141416"/>' + ''.join(q(x) for x in (-.066, .02, .106))
