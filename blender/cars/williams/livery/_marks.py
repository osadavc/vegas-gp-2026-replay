"""Sponsor marks as vector paths for the Williams artwork. Every mark is drawn in its own units; put() scales it into a box in millimetres.
Letters come from the closest installed font, turned into outlines, so sizes are exact and nothing depends on the rasteriser's text engine."""
import functools, math
from fontTools.ttLib import TTFont, TTCollection
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

L, P = '/System/Library/Fonts/', '/System/Library/Fonts/Supplemental/'
FONTS = {'avh': (L+'Avenir Next.ttc', 'Avenir Next Heavy'), 'avb': (L+'Avenir Next.ttc', 'Avenir Next Bold'), 'avd': (L+'Avenir Next.ttc', 'Avenir Next Demi Bold'), 'avm': (L+'Avenir Next.ttc', 'Avenir Next Medium'), 'avr': (L+'Avenir Next.ttc', 'Avenir Next Regular'),
         'avch': (L+'Avenir Next Condensed.ttc', 'Avenir Next Condensed Heavy'), 'opt': (L+'Optima.ttc', 'Optima Bold'), 'optx': (L+'Optima.ttc', 'Optima ExtraBlack'), 'hvb': (L+'HelveticaNeue.ttc', 'Helvetica Neue Bold'), 'hvm': (L+'HelveticaNeue.ttc', 'Helvetica Neue Medium'),
         'hvcb': (L+'HelveticaNeue.ttc', 'Helvetica Neue Condensed Black'), 'arb': (P+'Arial Black.ttf', None), 'fut': (P+'Futura.ttc', 'Futura Bold'), 'futm': (P+'Futura.ttc', 'Futura Medium'), 'char': (P+'Charter.ttc', 'Charter Roman'), 'iow': (P+'Iowan Old Style.ttc', 'Iowan Old Style Roman'),
         'bask': (P+'Baskerville.ttc', 'Baskerville SemiBold'), 'tim': (P+'Times New Roman.ttf', None), 'timb': (P+'Times New Roman Bold.ttf', None), 'lum': (P+'Luminari.ttf', None), 'gil': (P+'GillSans.ttc', 'Gill Sans Bold'), 'round': (P+'Arial Rounded Bold.ttf', None), 'imp': (P+'Impact.ttf', None)}


@functools.lru_cache(None)
def font(k):
    f, name = FONTS[k]
    if name is None: return TTFont(f, lazy=True)
    for t in TTCollection(f, lazy=True).fonts:
        n = t['name']; full = str(n.getDebugName(4)); fam = f'{n.getDebugName(16) or n.getDebugName(1)} {n.getDebugName(17) or n.getDebugName(2)}'
        if name in (full, fam): return t
    raise SystemExit(f'font not found: {name}')


def text(s, k, track=0, slant=0):
    """Outline of a string, y down: (path data, (x0, y0, x1, y1)) in thousandths of an em."""
    f = font(k); g, cm, u = f.getGlyphSet(), f.getBestCmap(), 1000/f['head'].unitsPerEm; x = 0; pen = SVGPathPen(g, lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')); b = [1e9, 1e9, -1e9, -1e9]
    for c in s:
        n = cm.get(ord(c), '.notdef'); q = g[n]; T = (u, 0, slant*u, -u, x, 0); q.draw(TransformPen(pen, T)); bp = BoundsPen(g); q.draw(TransformPen(bp, T))
        if bp.bounds: z = bp.bounds; b = [min(b[0], z[0]), min(b[1], z[1]), max(b[2], z[2]), max(b[3], z[3])]
        x += q.width*u + track
    return pen.getCommands(), b


def fit(s, k, x, y, w, h=None, fill='{c}', track=0, slant=0, cap=None):
    """Text scaled so that its ink fills the box (x, y, w, h); cap = letter whose height sets h (for words with descenders)."""
    d, b = text(s, k, track, slant); sx = w/(b[2]-b[0])
    if h is None: sy, top = sx, b[1]
    elif cap: c = text(cap, k)[1]; sy = h/(c[3]-c[1]); top = c[1]
    else: sy = h/(b[3]-b[1]); top = b[1]
    return f'<path d="{d}" fill="{fill}" transform="matrix({sx:.5f} 0 0 {sy:.5f} {x-b[0]*sx:.3f} {y-top*sy:.3f})"/>'


p = lambda d, c='{c}', **k: f'<path d="{d}" fill="{c}"' + ''.join(f' {a.replace("_", "-")}="{v}"' for a, v in k.items()) + '/>'
circ = lambda x, y, r, c='{c}', **k: f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{c}"' + ''.join(f' {a.replace("_", "-")}="{v}"' for a, v in k.items()) + '/>'
line = lambda d, w, c='{c}', cap='butt', join='miter': f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w:g}" stroke-linecap="{cap}" stroke-linejoin="{join}"/>'
MARKS = {}
def mark(w, h):
    def deco(f): MARKS[f.__name__] = (w, h, f); return f
    return deco


@mark(672, 101)
def komatsu():
    """Traced from qatar55_side_left.jpg and lv23_side_left.jpg."""
    return p('M0 15H37V56L60 15H100L82 57 106 101H64L41 61V101H4Z') + p('M150 14A48 44 0 1 1 149.9 14ZM150 43A15 15.5 0 1 0 150.1 43Z', fill_rule='evenodd') + p('M207 101 217 15H251L267 56 283 15H311L325 101H292L285 62 276 101H257L246 62 244 101Z') \
        + p('M326 101 355 15H394L425 101H391L375 58 361 101Z') + p('M416 15H475V101H439V45H420Z') + p('M474 0H508L505 23H476Z') + fit('S', 'arb', 502, 17, 76, 85) + p('M585 19H621V72A7 9 0 0 0 634 72V19H672V74A43 29 0 0 1 585 74Z')


def burst(cx, cy, r, c='#e8704a', n=12):
    """Claude spark: twelve uneven rays."""
    ln = [1, .86, .97, .84, 1, .88, .95, .9, 1, .85, .96, .88]; o = ''
    for i in range(n): a = 2*math.pi*(i + .12)/n; x, y = math.cos(a), math.sin(a); R = r*ln[i]; o += f'M{cx + x*r*.1:.2f} {cy + y*r*.1:.2f}L{cx + x*R:.2f} {cy + y*R:.2f}'
    return line(o, r*.17, c, 'round')


@mark(247, 52)
def claude(): return burst(26, 26, 25) + fit('Claude', 'char', 62, 4, 185, 45, track=-8)


@mark(247, 52)
def claude_mono(): return burst(26, 26, 25, '{c}') + fit('Claude', 'char', 62, 4, 185, 45, track=-8)


def dome(x, y, w, h):
    r = w/2; g = w*.115; lw = (w - 3*g)/4; top = y + r*1.02; d = f'M{x} {y+h-lw/2}V{y+r}A{r} {r} 0 0 1 {x+w} {y+r}V{y+h-lw/2}A{lw/2} {lw/2} 0 0 1 {x+w-lw} {y+h-lw/2}'
    for i in range(3): a = x + w - lw - i*(lw+g); d += f'V{top}A{g/2} {g/2} 0 0 0 {a-g:.3f} {top}V{y+h-lw/2}A{lw/2} {lw/2} 0 0 1 {a-g-lw:.3f} {y+h-lw/2}'
    return p(d + 'Z')


@mark(249, 40)
def kraken(): return dome(0, 2, 47, 36) + fit('kraken', 'avd', 53, 0, 196, 38.5, track=-14)
@mark(47, 36)
def kraken_icon(): return dome(0, 0, 47, 36)


@mark(620, 95)
def barclays():
    e = 'M47 95C24 82 8 62 6 36 3 32 1 27 2 21 5 23 8 24 11 24 7 18 7 12 9 7 14 15 21 20 29 20 32 13 36 9 41 8 40 5 42 1 47 0 53 0 57 3 58 8L64 11C61 12 59 14 58 17 60 19 62 20 66 20 74 20 81 15 85 7 88 12 88 18 84 24 87 24 90 23 93 21 94 27 92 32 89 36 87 62 71 82 47 95Z'
    return p(e) + ''.join(line(d, 2.6, '{b}') for d in ('M22 40C24 56 30 68 38 76', 'M34 44C35 58 39 68 45 74', 'M73 40C71 56 65 68 57 76', 'M61 44C60 58 56 68 50 74')) + fit('BARCLAYS', 'opt', 124, 15, 496, 72, track=20)


@mark(300, 46)
def duracell(): return fit('DURACELL', 'avb', 0, 0, 300, 46, track=-30) + p('M13 -1H16.5V47H13Z', '{b}')


@mark(100, 100)
def atl_a(): return p('M0 92 27 43C31 36 38 36 41 44 47 60 47 78 41 90 39 94 37 95 33 95H2C0 95 -1 94 0 92Z') + p('M50 2C52 -1 55 -1 57 2L99 88C101 92 99 95 95 95H68C63 95 61 94 59 90L45 60C35 40 38 20 50 2Z')


@mark(560, 70)
def atlassian(): return fit('ATLASSIAN', 'avb', 0, 0, 560, 70, track=18)


@mark(640, 70)
def a_atlassian(): return f'<g transform="translate(0 0) scale(.74)">{atl_a()}</g>' + fit('ATLASSIAN', 'avb', 90, 1, 550, 69, track=18)


@mark(270, 86)
def betway(): return fit('betway', 'avh', 0, 0, 270, 64, cap='b', track=-26)


@mark(560, 62)
def jackpot():
    return fit('J', 'avd', 0, 0, 36, 62) + fit('ACKPOT', 'avd', 44, 11, 262, 51, track=30) + fit('C', 'avd', 332, 0, 62, 62) + fit('ITY', 'avd', 408, 11, 110, 51, track=40)


def keeper_disc(cx, cy, r, c='#e9b52c', k='#17181c'):
    g = [f'M{-.52} {-.86}V{.86}', f'M{-.18} {-1}V{1}', f'M{-.18} 0L{.5} {-.72}', f'M{-.18} 0L{.5} {.72}', f'M{.22} 0L{.86} {-.62}', f'M{.22} 0L{.86} {.62}', f'M{-.86} {-.4}V{.4}']
    return circ(cx, cy, r, c) + f'<g transform="translate({cx} {cy}) scale({r*.94:g})">' + ''.join(line(d, .12, k) for d in g) + '</g>'


@mark(404, 76)
def keeper(): return keeper_disc(38, 38, 38) + fit('KEEPER', 'avd', 92, 14, 312, 48, track=20)


@mark(300, 48)
def zoox(): return line('M3 3H55L3 45H57', 6) + line('M108 3A21 21 0 1 1 107.9 3ZM190 3A21 21 0 1 1 189.9 3Z', 6) + line('M250 1 297 47M297 1 250 47', 6)


@mark(420, 118)
def stephens(): return fit('Stephens', 'bask', 0, 0, 420, 88, cap='S', track=2)


@mark(250, 82)
def brillio():
    r = lambda x, y, w, h: p(f'M{x} {y}H{x+w}V{y+h}H{x}Z')
    return fit('br', 'avd', 0, 0, 84, 62, track=-10) + r(94, 18, 12, 44) + circ(100, 6, 7) + r(118, 0, 12, 62) + r(142, 0, 12, 62) + circ(124, 75, 7) + circ(148, 75, 7) + r(166, 18, 12, 44) + circ(172, 6, 7) + fit('o', 'avd', 188, 16, 48, 48)


@mark(250, 56)
def bny(): return p('M0 6 60 28 0 50 15 28Z') + fit('BNY', 'hvb', 76, 0, 174, 56, track=-10)


@mark(260, 40)
def nuveen(): return fit('nuveen', 'avd', 0, 0, 260, 40, track=10)


@mark(300, 76)
def airia():
    o = ''; q = 13
    for a, b in (((14, 48), (30, 32)), ((30, 32), (46, 16)), ((38, 56), (54, 40)), ((62, 32), (78, 48)), ((46, 64), (62, 64))): o += line(f'M{a[0]} {a[1]}L{b[0]} {b[1]}', 9)
    for x, y in ((14, 48), (46, 16), (62, 32), (38, 40), (54, 48), (78, 48), (30, 60), (46, 68), (62, 62)): o += circ(x, y, 6.6)
    return o + fit('airia', 'avd', 102, 6, 198, 60, cap='i', track=0)


@mark(200, 34)
def vast(): return line('M4 6H40L22 31Z', 5, join='round') + fit('VAST', 'avd', 62, 3, 138, 29, track=130)


@mark(330, 26)
def luxury():
    return line('M1.5 1.5H38V24.5H1.5Z', 2.6) + fit('LC', 'avm', 8, 6, 24, 14, track=30) + fit('LUXURY CARD', 'avm', 60, 4, 270, 18, track=150)


@mark(300, 128)
def wilkinson():
    s = 'M36 12 150 58M264 12 150 58'
    return line('M70 4 236 104', 9, '{c}', 'round') + line('M230 4 64 104', 9, '{c}', 'round') + p('M0 34H300V78H0Z', '{b}') + p('M96 80H204V104H96Z', '{b}') + fit('WILKINSON', 'gil', 0, 36, 300, 40, track=20) + fit('SWORD', 'gil', 104, 82, 92, 20, track=90) \
        + line('M40 118C28 104 52 92 72 100L92 88M260 118C272 104 248 92 228 100L208 88', 7, '{c}', 'round', 'round')


@mark(120, 124)
def gulf():
    """Orange disc with a white band; a thin navy line and a white rim run round disc and band together (nose photos of both cars)."""
    disc = 'M60 7C89 7 109 27 109 53 109 77 88 101 71 112Q60 119 49 112C32 101 11 77 11 53 11 27 31 7 60 7Z'; band = 'M9 45H111Q113 45 113 47V81Q113 83 111 83H9Q7 83 7 81V47Q7 45 9 45Z'
    ring = lambda w, c: f'<path d="{disc}" fill="{c}" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"/><path d="{band}" fill="{c}" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"/>'
    return ring(13, '#fff') + ring(6.4, '#14226e') + ring(3, '#fff') + p(disc, '#f26a1b') + p(band, '#fff') + fit('Gulf', 'arb', 11, 47, 98, 34, '#14226e')


def oval(bg, ink, foot, footink):
    return f'<ellipse cx="110" cy="72" rx="108" ry="60" fill="{bg}"/><clipPath id="o"><ellipse cx="110" cy="72" rx="108" ry="60"/></clipPath><path d="M0 104H220V140H0Z" fill="{foot}" clip-path="url(#o)"/>' + circ(110, 20, 20, bg) + circ(110, 21, 15, '#c8202e') \
        + p('M110 9 113 17 121 15 116 21 121 28 113 26 110 34 107 26 99 28 104 21 99 15 107 17Z', '#fff') + fit('Estrella', 'lum', 42, 38, 136, 32, ink) + fit('Galicia', 'lum', 46, 70, 128, 32, ink) + fit('0,0', 'avd', 86, 109, 48, 17, footink)


@mark(220, 134)
def estrella(): return oval('#15171c', '#e9ecf1', '#1f8fd6', '#ffffff')
@mark(220, 134)
def estrella_white(): return oval('#eef1f6', '#16307c', '#eef1f6', '#1f8fd6')


@mark(220, 134)
def estrella_line(): return '<ellipse cx="110" cy="67" rx="106" ry="63" fill="none" stroke="#eef1f6" stroke-width="4"/>' + oval('none', '#eef1f6', '#eef1f6', '{b}').replace('#c8202e', '{b}')


@mark(400, 74)
def pirelli():
    return p('M0 74V4C0 1 2 0 5 0H360C388 0 400 8 400 22H52V38C52 52 44 56 32 56H26V74Z') + p('M26 18V38H30C33 38 34 37 34 33V18Z', '{b}') + fit('IRELLI', 'arb', 62, 32, 330, 42)


@mark(100, 66)
def w_logo(): return p('M0 0H22L30 42 48 0H64L70 42 88 0H100L78 66H58L51 28 36 66H14Z')


@mark(300, 190)
def nmc():
    return p('M0 0 34 -8 70 66 60 0 92 -8 112 104 80 112 42 34 54 112 20 118Z', transform='translate(0 20)') + p('M104 34 140 26 160 84 164 20 200 12 230 118 198 126 184 70 176 130 152 134 128 80 134 140 104 146Z') \
        + line('M292 84A40 44 0 1 0 296 150', 26, '{c}') + fit('2', 'avh', 246, 92, 34, 46)


@mark(100, 100)
def fia_disc(): return line('M50 4A46 46 0 1 1 49.9 4Z', 5) + fit('FIA', 'avb', 22, 36, 56, 28)


@mark(76, 76)
def e_ring(): return circ(38, 38, 36, '#0b0c14') + line('M38 4A34 34 0 1 1 37.9 4Z', 5, '#f1f2f7') + line('M38 9.5A28.5 28.5 0 1 1 37.9 9.5Z', 3.2, '#d01c34') + p('M24 20H54V27H33V34H50V41H33V56H24Z', '#d01c34')


@mark(100, 100)
def badge(): return circ(50, 50, 48, '#f2c41c') + p('M2 50A48 48 0 0 0 98 50L66 58 34 52Z', '#d3202c') + p('M2 50A48 48 0 0 0 34 95L50 50Z', '#f4f4f4') + ''.join(circ(50 + 17*math.cos(a), 50 + 17*math.sin(a), 11, '#22242c') for a in (-1.6, .5, 2.6)) + circ(50, 50, 8, '#2f53c9')


@mark(330, 74)
def fwa(): return fit('FWA', 'avh', 0, 8, 128, 54) + fit('FRANK', 'avb', 144, 6, 56, 14) + fit('WILLIAMS', 'avb', 144, 25, 90, 14) + fit('ACADEMY', 'avr', 144, 44, 90, 14)


def num55(d, x):
    """Race number digits as on the nose: heavy and squared."""
    return {'5': p('M4 0H72V24H31V38C36 35 41 34 47 34 66 34 76 47 76 66 76 89 61 102 38 102 16 102 2 91 0 72H27C28 78 32 81 38 81 45 81 49 76 49 67 49 58 45 54 38 54 33 54 30 56 28 60H4Z', transform=f'translate({x} 0)'),
            '2': p('M2 34C2 12 17 -1 39 -1 61 -1 75 11 75 31 75 45 68 54 55 64L36 78H76V101H1V79L36 51C44 45 48 40 48 33 48 25 45 21 39 21 32 21 29 26 29 36H2Z', transform=f'translate({x} 0)'),
            '3': p('M3 0H72V22L51 40C67 42 76 52 76 68 76 89 61 102 38 102 15 102 1 91 0 70H27C28 77 32 81 38 81 45 81 49 76 49 68 49 60 44 56 35 56H25V38L42 23H3Z', transform=f'translate({x} 0)')}[d]


@mark(160, 102)
def n55(): return num55('5', 0) + num55('5', 83)
@mark(160, 102)
def n23(): return num55('2', 0) + num55('3', 83)


@mark(270, 130)
def team():
    """ATLASSIAN Williams F1 TEAM, on the front of the halo."""
    return f'<g transform="scale(.3)">{atl_a()}</g>' + fit('ATLASSIAN', 'avb', 42, 2, 226, 26, track=26) + p('M0 38H270V42H0Z') + fit('Williams', 'avh', 0, 52, 270, 44, cap='W', track=-20) + fit('F1 TEAM', 'avb', 82, 108, 106, 17, track=60)
@mark(100, 60)
def newera(): return p('M8 4 60 0 52 34 0 38ZM22 12 18 28 24 27 26 18 32 26 40 24 44 9 38 10 36 18 30 11Z', fill_rule='evenodd') + fit('NEW ERA', 'avb', 0, 46, 70, 13, track=40)


def put(name, x, y, w=None, h=None, rot=0, c='#f4f6fa', b='#0b0c10', opacity=None, flip=False):
    """Place a mark with its centre at (x, y). Give w or h, or both to stretch it to the measured box."""
    W, H, f = MARKS[name]; sx = (w/W) if w else h/H; sy = (h/H) if h else sx; s = f().replace('{c}', c).replace('{b}', b)
    return f'<g transform="translate({x:g} {y:g}) rotate({rot:g}) scale({sx:.5f} {sy:.5f}) translate({-W/2:g} {-H/2:g})"' + (f' opacity="{opacity}"' if opacity else '') + f'>{s}</g>'


if __name__ == '__main__':                                                     # proof sheet
    import sys
    o = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 1500"><path d="M0 0H1600V1500H0Z" fill="#1a2452"/>'; x = y = 0
    for i, n in enumerate(MARKS): o += put(n, 200 + 400*(i % 4), 75 + 165*(i//4), **({'w': 340} if MARKS[n][0]/MARKS[n][1] > 2.6 else {'h': 125}), b='#1a2452')
    open(sys.argv[1], 'w').write(o + '</svg>')
