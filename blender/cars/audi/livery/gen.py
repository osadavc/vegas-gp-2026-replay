#!/usr/bin/env python3
"""Draws every Audi R26 livery SVG (Las Vegas 2026) from measured positions. Design-frame mm, 1 SVG unit = 1 mm.
  uv run --with fonttools python blender/cars/audi/livery/gen.py
Marks come from _marks.json (vector outlines, 1000 units high, traced from the partner logos on the team's website);
plain words are converted to outlines from the closest installed font. Positions: research/cars/audi/spec.json, livery_marks."""
import json, math, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); M = json.load(open(os.path.join(HERE, '_marks.json')))
# neutral-light colours. Silver is a warm titanium, satin; black is visible carbon under satin lacquer; red is gloss
SILVER, BLACK, RED, INK, WHITE, GREY = '#b2b3b0', '#0f0f0f', '#e80e08', '#121212', '#ffffff', '#c4c6c4'
BPG, BPY, BPL, YEL = '#0cbf45', '#ffe500', '#a5dc3c', '#f2e21b'
SPLIT = 2100                                                                   # silver ahead, carbon/red behind
BOX = {'side_L': (-1300, -1200, 5700, 1200), 'side_R': (-4400, -1200, 5700, 1200), 'top': (-1300, -1000, 5700, 2000), 'front': (-1000, -1200, 2000, 1200), 'rear': (-1000, -1200, 2000, 1200), 'helmet': (-180, -90, 360, 150)}


def path(d, tf='', fill=INK, extra=''): return f'<path d="{d}" fill="{fill}" fill-rule="evenodd"{f" transform={chr(34)}{tf}{chr(34)}" if tf else ""} {extra}/>'


def mark(n, TL, TR, BL, fill=INK, extra=''):
    """Put a mark on the parallelogram given by three corners (SVG units)."""
    m = M[n] if isinstance(n, str) else n; w, h = m['w'], m['h']; a, b = (TR[0]-TL[0])/w, (TR[1]-TL[1])/w; c, d = (BL[0]-TL[0])/h, (BL[1]-TL[1])/h
    return path(m['d'], f'matrix({a:.5f} {b:.5f} {c:.5f} {d:.5f} {TL[0]:.2f} {TL[1]:.2f})', fill, extra)


def at(n, cx, cy, h=None, w=None, rot=0, fill=INK, slant=0, extra=''):
    """Centre a mark at (cx, cy); give its height, its width or both. rot: degrees clockwise as seen."""
    m = M[n] if isinstance(n, str) else n; r = m['w']/m['h']; w = w or h*r; h = h or w/r; a = math.radians(rot); X, Y = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); p = lambda u, v: (cx + u*X[0] + v*Y[0], cy + u*X[1] + v*Y[1])
    return mark(m, p(-w/2 + slant*h, -h/2), p(w/2 + slant*h, -h/2), p(-w/2, h/2), fill, extra)


FONTS = {'av_it': ('/System/Library/Fonts/Avenir Next Condensed.ttc', 'AvenirNextCondensed-HeavyItalic'), 'helv': ('/System/Library/Fonts/HelveticaNeue.ttc', 'HelveticaNeue-Medium'), 'helvb': ('/System/Library/Fonts/HelveticaNeue.ttc', 'HelveticaNeue-Bold'), 'av': ('/System/Library/Fonts/Avenir Next.ttc', 'AvenirNext-Medium'), 'avb': ('/System/Library/Fonts/Avenir Next.ttc', 'AvenirNext-Bold'), 'avd': ('/System/Library/Fonts/Avenir Next.ttc', 'AvenirNext-DemiBold'), 'fut': ('/System/Library/Fonts/Supplemental/Futura.ttc', 'Futura-Bold')}
_F = {}


def text(s, font='helv', track=0):
    """Outline a word. Returns a mark (1000 units = cap height or tallest letter)."""
    from fontTools.ttLib import TTCollection; from fontTools.pens.svgPathPen import SVGPathPen; from fontTools.pens.transformPen import TransformPen; from fontTools.pens.boundsPen import BoundsPen
    if font not in _F: f, ps = FONTS[font]; _F[font] = next(t for t in TTCollection(f).fonts if t['name'].getDebugName(6) == ps)
    t = _F[font]; g, c, hm = t.getGlyphSet(), t.getBestCmap(), t['hmtx']; x = 0; it = []
    for ch in s: it.append((c[ord(ch)], x)); x += hm[c[ord(ch)]][0] + track*t['head'].unitsPerEm/1000
    b = [1e9, 1e9, -1e9, -1e9]
    for n, x0 in it:
        p = BoundsPen(g); g[n].draw(p)
        if p.bounds: b = [min(b[0], p.bounds[0]+x0), min(b[1], p.bounds[1]), max(b[2], p.bounds[2]+x0), max(b[3], p.bounds[3])]
    k = 1000/(b[3]-b[1]); sp = SVGPathPen(g, ntos=lambda v: f'{v:.1f}')
    for n, x0 in it: g[n].draw(TransformPen(sp, (k, 0, 0, -k, (x0-b[0])*k, b[3]*k)))
    return dict(w=(b[2]-b[0])*k, h=1000, d=sp.getCommands())


def warp(n, f):
    """Bend a mark: every point (u, v), both 0..1 of its box, goes to f(u, v). Curves are cut into short pieces first."""
    m = M[n] if isinstance(n, str) else n; tok = re.findall(r'[MLCHVQZz]|-?\d+\.?\d*', m['d']); i = 0; out = []; cur = (0, 0); st = cur; cmd = None
    P = lambda x, y: '%.1f %.1f' % f(x/m['w'], y/m['h'])
    def line(a, b):
        k = max(1, int(math.dist(a, b)//60)); return ''.join('L' + P(a[0]+(b[0]-a[0])*j/k, a[1]+(b[1]-a[1])*j/k) for j in range(1, k+1))
    while i < len(tok):
        if tok[i].isalpha(): cmd = tok[i]; i += 1
        if cmd in 'Zz': out.append('Z'); cur = st; continue
        n_ = {'M': 2, 'L': 2, 'C': 6, 'H': 1, 'V': 1, 'Q': 4}[cmd]; v = [float(t) for t in tok[i:i+n_]]; i += n_
        if cmd == 'M': cur = st = (v[0], v[1]); out.append('M' + P(*cur)); cmd = 'L'; continue
        if cmd in 'LHV': b = {'L': (v[0], v[-1]), 'H': (v[0], cur[1]), 'V': (cur[0], v[0])}[cmd]; out.append(line(cur, b)); cur = b; continue
        q = [cur] + [(v[j], v[j+1]) for j in range(0, n_, 2)]; k = 8
        for j in range(1, k+1):
            t = j/k; z = q
            while len(z) > 1: z = [((1-t)*a[0]+t*b[0], (1-t)*a[1]+t*b[1]) for a, b in zip(z, z[1:])]
            out.append('L' + P(*z[0]))
        cur = q[-1]
    return ''.join(out)


def poly(p, fill): return f'<polygon points="{" ".join(f"{x:.0f},{y:.0f}" for x, y in p)}" fill="{fill}"/>'
def rect(x0, y0, x1, y1, fill): return f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="{fill}"/>'


def save(name, items, box=None, defs=''):
    b = box or BOX[name.split('.')[0] if name.split('.')[0] in BOX else 'helmet']; v = name.split('.')[0]
    # side art was measured on photos with the body above race ride height: 12.7 mm at the front axle, 39 mm at the rear (build.py, lift)
    if name.startswith(('side_', 'endplates_')) and not name.endswith('.halo'): items = [f'<g transform="matrix(1 {-.007735 if v.endswith("R") else .007735} 0 1 0 12.7)">', *items, '</g>']
    open(os.path.join(HERE, name + '.svg'), 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(map(str, b))}">{f"<defs>{defs}</defs>" if defs else ""}\n' + '\n'.join(items) + '\n</svg>\n')


FLOWER = f'<radialGradient id="bpg" gradientUnits="objectBoundingBox" cx=".5" cy=".5" r=".5"><stop offset=".22" stop-color="#ffffff"/><stop offset=".28" stop-color="{BPY}"/><stop offset=".48" stop-color="{BPY}"/><stop offset=".55" stop-color="{BPL}"/><stop offset=".68" stop-color="{BPL}"/><stop offset=".76" stop-color="{BPG}"/></radialGradient>'
def flower(cx, cy, r): return f'<circle cx="{cx}" cy="{cy}" r="{r*.5}" fill="{BPY}"/><circle cx="{cx}" cy="{cy}" r="{r*.27}" fill="#fff"/>' + at('bp_flower', cx, cy, h=2*r, fill='url(#bpg)')


# race numbers, outlined from the studio photos: (units are photo pixels, scaled when placed)
def number(n):
    five = 'M48 0L373 0L373 46L136 46L123 93C153 87 188 84 223 84C343 84 415 118 415 172C415 228 333 260 203 260C133 260 58 253 0 242L0 186C58 202 123 210 178 210C258 210 298 195 298 173C298 148 258 133 188 133C128 133 68 137 10 146Z'
    two = 'M30 21C68 6 118 0 163 0C262 0 322 36 322 76C322 106 290 136 238 166L148 214L326 214L326 262L0 262L0 214L158 133C193 113 210 96 210 79C210 59 190 47 153 47C108 47 68 57 30 73Z'
    seven = 'M334 5L661 5L661 51L455 262L336 262L543 50L334 50Z'
    return dict(w=415, h=260, d=five) if n == 5 else dict(w=661, h=262, d=two + seven)


# joint between cover and outer panel, paint seam and the quick-release fasteners of the right side, placed from the Las Vegas and Austin photos (x, |y|, z)
JOINT = [(1445, 556, 617), (1558, 566, 610), (1676, 566, 594), (1785, 560, 560), (1875, 555, 506), (1950, 550, 463), (2025, 541, 420), (2100, 524, 374), (2175, 522, 340), (2250, 524, 326), (2400, 512, 322), (2540, 474, 326)]
SCREWS = [(1445, 541, 616), (1579, 553, 603), (1667, 555, 592), (1767, 423, 551), (1901, 413, 520), (1852, 575, 546), (1952, 536, 459), (2041, 421, 480), (2015, 522, 424), (1972, 317, 708), (1876, 332, 695), (2009, 219, 727), (2062, 335, 700), (2119, 405, 509), (2160, 420, 445), (2288, 404, 440), (2095, 497, 383), (2070, 646, 463), (1837, 702, 521), (1579, 647, 601), (2660, 196, 717), (2558, 199, 722), (2601, 160, 725), (2591, 251, 717), (2444, 426, 374), (2284, 403, 456), (2527, 384, 461), (2429, 157, 854), (2578, 106, 879)]
def seams(P, top):
    """paint seam in every view; the joint only from above, where it lies at the bottom of the V. P turns (x, |y|, z) into a point of the drawing"""
    f = lambda L: 'M' + 'L'.join('%.1f %.1f' % P(*q) for q in L); C = [JOINT[0]] + [tuple(a + (b-a)*k/8 for a, b in zip(p, q)) for p, q in zip(JOINT, JOINT[1:]) for k in range(1, 9)]
    o = [f'<path d="{f([(SPLIT, 200, 735), (SPLIT, 330, 705), (SPLIT, 400, 540), (SPLIT, 524, 374), (SPLIT, 600, 460), (SPLIT, 690, 380), (SPLIT, 690, 205)])}" fill="none" stroke="#2c2c2c" stroke-width="1.8"/>']
    return o + ([f'<path d="{f(C[:29])}" fill="none" stroke="#5c5d5b" stroke-width="1.8" stroke-linejoin="round"/>', *[f'<path d="{f(C[a:a+9])}" fill="none" stroke="#141414" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>' for a, w in zip(range(28, len(C)-1, 8), (3, 4, 5, 5, 4.5, 4, 3, 2, 1.5, 1.2))]] if top else [])

# ---------------------------------------------------------------- side views (sidepods, engine cover, nose flank)
RED_TOP = [(SPLIT, 683), (2186, 663), (2276, 648), (2344, 633), (2451, 602), (2526, 581), (2618, 554), (2728, 518), (2765, 500), (2788, 478), (2797, 455)]     # read in the Las Vegas overhead and Austin photos
def side(R):
    sx = -1 if R else 1; pt = lambda x, z: (sx*x, -z); o = []
    o.append(poly([pt(*p) for p in [(SPLIT, 1200), (3420, 1200), (3420, 0), (SPLIT, 0)]], BLACK))
    o.append(poly([pt(*p) for p in RED_TOP + [(2799, 343), (2800, 228), (2790, 205), (SPLIT, 200)]], RED))
    o.append(poly([pt(*p) for p in [(968, 366), (1024, 356), (1122, 309), (1210, 270), (1300, 224), (1400, 206), (SPLIT, 204), (SPLIT, 0), (968, 0)]], BLACK))   # carbon skirt under the silver
    def q(n, x0, x1, zt, zb, fill=INK, dz=0):                                  # box from x0 to x1; dz = drop of the baseline over its length towards the rear
        o.append(mark(n, pt(x1, zt-dz), pt(x0, zt), pt(x1, zb-dz), fill) if R else mark(n, pt(x0, zt), pt(x1, zt-dz), pt(x0, zb), fill))
    # Revolut on the sidepod is a decal (livery.json), so that it stays on the outer face: corners (1535, 590) (2050, 499) (1520, 467) (2035, 382)
    q('nexo', 504, 897, 625, 546)
    o.append(at('audi', sx*2338, -904, w=291, fill=RED))
    o += [flower(sx*3170, -842, 60), at('bp_text', sx*3054, -862, h=60, rot=sx*9.6, fill=BPG)]
    # nose flank: ElevenLabs climbing with the nose line, FIA roundels behind it
    a, b = (-832, 381), (-538, 457); hh = 33
    o.append(mark('elevenlabs', pt(*b), pt(*a), pt(b[0]+8, b[1]-hh)) if R else mark('elevenlabs', pt(*a), pt(*b), pt(a[0]+8, a[1]-hh)))
    # FIA badge: two ovals, black with a white band and the letters; two yellow-green rings on the chassis side (Las Vegas and Mexico photos)
    B_ = [f'<ellipse cx="{sx*cx}" cy="-455" rx="23.5" ry="39"' for cx in (-475, -428)]; o += [b + ' fill="#17181a"/>' for b in B_] + [rect(*sorted((sx*-497, sx*-406))[:1], -470, sorted((sx*-497, sx*-406))[1], -440, WHITE), at(text('FIA', 'helvb', 60), sx*-451.5, -455, w=80, h=22, fill=INK)] + [b + f' fill="none" stroke="{WHITE}" stroke-width="3.4"/>' for b in B_]
    o += [f'<ellipse cx="{sx*-142}" cy="{-z}" rx="11" ry="14" fill="none" stroke="#cfe81a" stroke-width="5.5"/>' for z in (577.6, 451.6)]
    o += seams(lambda x, y, z: (sx*x, -z), 0); save('side_R' if R else 'side_L', o, defs=FLOWER)
side(0); side(1)

# floor board ahead of the sidepod
for s, R in (('L', 0), ('R', 1)):
    sx = -1 if R else 1; save(f'side_{s}.board_{s}', [rect(*((-1400, -500, -600, 0) if R else (600, -500, 1400, 0)), BLACK), at('ninjaone', sx*887, -318, w=368, fill=WHITE, extra='')])

# ---------------------------------------------------------------- from above
def top():
    o = []; n = lambda *a, **k: o.append(at(*a, **k))
    o.append(rect(SPLIT, -1000, 4400, 1000, BLACK))
    for s in (1, -1): o.append(poly([(SPLIT, s*352), (2186, s*358), (2276, s*359), (2344, s*358), (2451, s*352), (2526, s*346), (2618, s*343), (2740, s*366), (2790, s*400), (2797, s*470), (2799, s*1000), (SPLIT, s*1000)], RED))
    n('audi', -1144, 0, w=168, h=51, rot=90, fill=RED); n('R', -998, 2, h=126, rot=90); n(text('LBX', 'helv', 90), -868, 4, w=80, h=20, rot=90); o.append(poly([(-862, -51), (-853, -72), (-859, -76), (-871, -56)], INK) + poly([(-873, -60), (-863, -80), (-866, -88), (-880, -66)], INK) + rect(-813.6, -104, -812, 104, '#8f908e'))     # marks read in four race photos
    n('visitqatar', -506, 0, w=180, h=82, rot=90); n('pirelli', -371, 0, w=180, h=37, rot=90); n('perk', -250, 0, w=180, h=86, rot=90)
    o.append('<g data-driver="5">' + at(number(5), -22, 0, w=112, h=152, rot=90, fill=RED) + '</g>'); o.append('<g data-driver="27">' + at(number(27), -22, 0, w=172, h=152, rot=90, fill=RED) + '</g>')
    n('adidas', 210, 0, w=124, h=77, rot=90)
    o.append('<rect x="386" y="-32" width="162" height="64" rx="16" fill="none" stroke="#7f807e" stroke-width="2.4"/>')     # hatch: silver like the nose, only its joint shows
    # yellow and red round sticker, left of the centreline
    o.append(f'<circle cx="678" cy="110" r="40" fill="{BPY}"/><path d="M678 70A40 40 0 0 1 678 150Z" fill="{RED}"/><circle cx="668" cy="104" r="15" fill="#6f8fc4"/><circle cx="690" cy="122" r="11" fill="#f4f4f4"/>')
    for s in (1, -1): n('nexo_n', 839, s*109, w=88, h=54, rot=-90); n('nexo_text', 906, s*112, w=104, h=25, rot=-90)
    for s, r in ((1, 0), (-1, 180)):                                           # cockpit flanks and sidepod tops; the two sides are turned, not mirrored
        n('camozzi', 1175, s*359, w=133, rot=r + s*27)
        y_ = lambda x: s*(222 + (x-1087)*.238); xa, xb = (1272, 1146) if s > 0 else (1148, 1276); t = r + 180 + s*13.4
        o.append(at('hyatt_worldof', xa, y_(xa), w=127, h=21, rot=t)); o.append(at('hyatt_hyatt', xb, y_(xb), w=113, h=23, rot=t))
        o.append('<g data-driver="5">' + at(text('BORTOLETO', 'helv', 40), 1979, s*285, w=154, h=19, rot=r) + '</g>'); o.append('<g data-driver="27">' + at(text('HULKENBERG', 'helv', 40), 1979, s*285, w=160, h=19, rot=r) + '</g>')
    for s in (1, -1): o += seams(lambda x, y, z: (x, s*y), 1)
    save('top', o)
top()

# ---------------------------------------------------------------- halo (its own drawings, so nothing from the nose or shoulders lands on it)
save('top.halo', [at('R', 1015, 4, h=84, w=69, rot=90)])
# marks on the rear edge of the ring are decals (livery.json): rings, bp, visitQATAR on one line
save('decal_audi', [path(M['audi']['d'], fill=RED)], (0, 0, round(M['audi']['w']), round(M['audi']['h']))); save('decal_bp_flower', [path(M['bp_flower']['d'])], (0, 0, round(M['bp_flower']['w']), round(M['bp_flower']['h']))); save('decal_bp_text', [path(M['bp_text']['d'])], (0, 0, round(M['bp_text']['w']), round(M['bp_text']['h'])))
save('decal_visitqatar_line', [mark(text('visit', 'av', 30), (0, 40), (500, 40), (0, 230)), mark('qatar_qatar', (535, 4), (1385, 4), (535, 240))], (0, 0, 1385, 240))
save('decal_E', [f'<circle cx="60" cy="60" r="53" fill="none" stroke="#f0d9d6" stroke-width="11"/><circle cx="60" cy="60" r="53" fill="none" stroke="{RED}" stroke-width="4"/><path d="M40 28H84V44H58V52H80V68H58V77H85V93H40Z" fill="{RED}" stroke="#f0d9d6" stroke-width="3.5"/>'], (0, 0, 120, 120))
save('decal_screw', ['<circle cx="5" cy="5" r="4.3" fill="#c4c5c1" stroke="#5a5b5d" stroke-width="1.3"/><path d="M3.2 5h3.6" stroke="#4a4b4d" stroke-width="1.4"/>'], (0, 0, 10, 10))
save('decal_warn', [poly([(18, 1), (35, 31), (1, 31)], '#efe21c'), '<path d="M18 7L30 28.5H6Z" fill="none" stroke="#3a3a20" stroke-width="1.3"/><path d="M20 11L14 20H19L16 27" fill="none" stroke="#3a3a20" stroke-width="2"/>'], (0, 0, 36, 32))
save('front.halo', [*[at('gillette' if 'gillette' in M else 'gilette', s*190, -852, w=92, rot=s*7) for s in (1, -1)]])
for s, R in (('L', 0), ('R', 1)): sx = -1 if R else 1; save(f'side_{s}.halo', [at('hyatt_worldof', sx*(1303 if not R else 1403), -(829 if not R else 811), w=128, h=17.6, rot=sx*10.2), at('hyatt_hyatt', sx*(1420 if not R else 1286), -(808 if not R else 832), w=88, h=19.4, rot=sx*10.2)])
save('rear.halo_in', [at('revolut', 4.4, -846, w=117, fill=WHITE)])
# the black inner face of the halo runs out in silver on the two rear legs (T-camera, lap 27)
for s, R in (('L', 0), ('R', 1)): sx = -1 if R else 1; save(f'side_{s}.halo_in', [poly([(sx*1640, -900), (sx*1735, -640), (sx*2000, -640), (sx*2000, -900)], SILVER)])
m_ = text('store.audif1.com', 'avd'); save('decal_store', [path(m_['d'], fill=WHITE)], (0, 0, round(m_['w']), round(m_['h'])))


# ---------------------------------------------------------------- front and rear views
pill = lambda y, w: f'<rect x="{y-w/2}" y="-741" width="{w}" height="21" rx="7" fill="#2b2b2c"/><rect x="{y-w/2+3}" y="-738" width="{w-6}" height="15" rx="4.5" fill="#c9c5c6"/><path d="M{y-w/2+7} -730.5H{y+w/2-7}" stroke="#7d7a7c" stroke-width="2.5"/>'
save('front', [at('revolut', -631, -731, w=84, fill=INK), pill(-573, 29), at('revolut', 634, -731, w=82, fill=INK), pill(576, 29)])     # mirror faces, read in the Las Vegas night photo
for n in ('visitqatar', 'castrol', 'revolut'): save('decal_' + n, [path(M[n]['d'])], (0, 0, round(M[n]['w']), round(M[n]['h'])))

# ---------------------------------------------------------------- front wing from above. The lettering is sheared along the swept flaps
def fw():
    # letter feet, and the top of the tall letters, along each flap (read from the Las Vegas and Mexico front photos on the finished surface)
    Y = [120, 150, 217, 274, 300, 380, 420, 440, 480, 520, 560]; FT = [-938, -934, -906, -884, -870, -833, -811, -795, -764, -734, -700]; H = [150, 158, 178, 190, 193, 196, 197, 199, 204, 209, 214]
    def lin(T, y): i = max(0, min(len(Y)-2, next((k-1 for k, v in enumerate(Y) if v >= y), len(Y)-2))); return T[i] + (T[i+1]-T[i])*(y-Y[i])/(Y[i+1]-Y[i])
    y0, y1 = 150, 552; o = []
    le = [(-1240, 0), (-1206, 131), (-1186, 200), (-1167, 260), (-1147, 320), (-1120, 400), (-1094, 480), (-1062, 560), (-1036, 620), (-1019, 655)]; o.append(poly([(x+15, y) for x, y in le] + [(-420, 655), (-420, -655)] + [(x+15, -y) for x, y in le[::-1]], SILVER))
    for s in (1, -1):                                                          # reads from the front: car right to car left; letter feet towards the nose
        def f(u, v, s=s): y = y0+(y1-y0)*u if s > 0 else y1-(y1-y0)*u; return lin(FT, y) + lin(H, y)*(1-v), s*y
        o.append(path(warp('revolut', f)))
        o.append(poly([(-1100, s*656), (-300, s*656), (-300, s*1000), (-1100, s*1000)], BLACK))
    save('wing_front', o, BOX['top'])
fw()
save('wing_rear', [rect(-1000, -1200, 1000, 0, BLACK), at('revolut', 0, -870, w=604, h=126, fill=GREY)], BOX['rear'])
save('wing_rear_top', [rect(3300, -1000, 4300, 1000, BLACK), at('audi', 3944, 0, w=622, h=188, rot=90, fill=RED)], BOX['top'])

# ---------------------------------------------------------------- endplates, outside and inside
for s, R in (('L', 0), ('R', 1)):
    sx = -1 if R else 1; pt = lambda x, z: (sx*x, -z); o = [rect(*((-4400, -1200, 1300, 0) if R else (-1300, -1200, 4400, 0)), BLACK)]
    o.append(at('qatar_visit', sx*-612, -279, w=196, h=69, fill=WHITE, rot=0)); o.append(at('qatar_qatar', sx*-658, -196, w=290, h=80, fill=WHITE))     # Las Vegas side photo
    o.append(at('revolut', sx*3843, -876, w=464, h=100, fill=WHITE, rot=sx*-1)); save(f'endplates_{s}', o, BOX['side_' + s])
# the inner face of the LEFT plate is seen from the car's right (reads rear to front), the right plate from the left
save('side_R.fw_endplate_L', [rect(-4400, -1200, 1300, 0, BLACK), mark('icberlin', (489, -306), (791, -318), (497, -257), WHITE)], BOX['side_R'])
save('side_L.fw_endplate_R', [rect(-1300, -1200, 4400, 0, BLACK), mark('icberlin', (-791, -318), (-489, -306), (-799, -260), WHITE)], BOX['side_L'])

# name panel on the upper front arms, painted mirror blades, headrest. All read from the driver's side
for S_, s in (('L', 1), ('R', -1)):
    ex, ey, tx, ty, nx, ny = (-11, 430, -28, 321, 1, 297) if s > 0 else (-34, -236, -14, -354, 19, -388); k = -90 - s*8     # overhead Las Vegas photo
    e = [at(text('Extreme', 'helvb'), tx, ty, w=150, h=31, rot=k, fill=WHITE), at(text('networks', 'helv', 60), nx, ny, w=86, h=15, rot=k, fill=WHITE)]
    e.append(f'<g transform="translate({ex} {ey}) rotate({k})"><path d="M-23 -10Q-23 -24 -9 -24H23V24H-23Z" fill="{WHITE}"/><path d="M23 -11H-8V13H23" fill="none" stroke="{BLACK}" stroke-width="6"/></g>')
    save(f'top.arm_name_{S_}', [rect(-400, -1000, 400, 1000, BLACK), *e]); save(f'top.mirror_blade_{S_}', [at('aleph', 1012, s*266, w=112, rot=-90 + s*8, fill=INK)])
def braun(cx, cy, w, rot):                                                     # drawn with strokes: arched A that stands taller than the other letters
    L = ['M11 11V89H36Q56 89 56 69Q56 50 36 50H11M34 50Q52 50 52 30Q52 11 34 11H11', 'M85 89V11H108Q126 11 126 31Q126 51 108 51H85M106 51L128 89', 'M156 89V-14Q156 -34 176 -34Q196 -34 196 -14V89M156 52H196', 'M226 11V69Q226 89 246 89Q266 89 266 69V11', 'M296 89V31Q296 11 316 11Q336 11 336 31V89']; k = w/347
    return f'<g transform="translate({cx} {cy}) rotate({rot}) scale({k:.4f}) translate(-173.5 -50)" fill="none" stroke="{WHITE}" stroke-width="21" stroke-linejoin="round">' + ''.join(f'<path d="{d}"/>' for d in L) + '</g>'


PAD = '#0b0b0c'
save('top.headrest', [rect(900, -400, 2000, 400, PAD), *[braun(1236, s*204, 98, (180 if s > 0 else 0) + s*5) for s in (1, -1)]])
save('front.headrest', [rect(-400, -900, 400, -400, PAD), *[braun(s*226, -697, 72, 0) for s in (1, -1)]])
save('top.wheel_rings', [rect(900, -200, 1300, 200, BLACK), at('audi', 1127, 0, w=72, h=24, rot=90, fill=RED)])
print('livery drawn')
