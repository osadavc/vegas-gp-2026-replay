"""Draws the Las Vegas 2026 livery of the Aston Martin as SVG sheets in design-frame mm. Run: uv run --with numpy --with fonttools python gen_livery.py
Positions were read from race photos unwrapped onto this car's surface (research/cars/astonmartin/dossier.md); marks.json holds the outlines."""
import json, math, os, re, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..'))
import spec_data
MK = json.load(open(os.path.join(H, 'marks.json'))); TC = json.load(open(os.path.join(H, 'tcam_marks.json')));      # TC: marks fitted to the broadcast T-camera picture of car 18 and carried onto this surface
SP = spec_data.numbers(); XC = SP['xc']
G, K, W, B, FB, Y, RED = '#2b7b64', '#0d0f11', '#e8ebec', '#1f2fd0', '#1c78d8', '#c9dc28', '#d8232a'; VB, VD, JY = '#3aa0e0', '#1c2f7a', '#e2b21c'; LY = '#acdf2c'      # lime of the hoop lines: greener than the marks (hue 84 in 32 broadcast frames)
BOX = {'side_L': (-1300, -1200, 5700, 1200), 'side_R': (-4400, -1200, 5700, 1200), 'top': (-1300, -1000, 5700, 2000), 'front': (-1000, -1200, 2000, 1200), 'rear': (-1000, -1200, 2000, 1200)}
FONT = {}


def glyphs(s, wt=700, italic=0):
    """Outline of a word in Avenir Next: cap height 1, baseline at 0. Returns (path data, width). The SVG renderer ignores textLength, so words are drawn as shapes."""
    from fontTools.pens.svgPathPen import SVGPathPen; from fontTools.pens.transformPen import TransformPen; from fontTools.ttLib import TTCollection
    if not FONT: FONT.update({f['name'].getDebugName(4): f for f in TTCollection('/System/Library/Fonts/Avenir Next.ttc').fonts})
    f = FONT['Avenir Next ' + {500: 'Medium', 600: 'Demi Bold', 700: 'Bold', 800: 'Heavy', 900: 'Heavy'}[wt] + (' Italic' if italic else '')]; gs, cm = f.getGlyphSet(), f.getBestCmap(); k = 1/f['OS/2'].sCapHeight; pen = SVGPathPen(gs, lambda v: '%.4f' % v); x = 0
    for c in s: g = cm[ord(c)]; gs[g].draw(TransformPen(pen, (k, 0, 0, -k, x*k, 0))); x += f['hmtx'][g][0]
    return pen.getCommands(), x*k


def word(s, x, y, h, w, f, wt=700, italic=0, bold=0):
    """Word with its left edge at x, baseline y, cap height h and width w."""
    d, n = glyphs(s, wt, italic); return f'<path transform="translate({x},{y}) scale({w/n:.5f},{h:.5f})" d="{d}" fill="{f}"' + (f' stroke="{f}" stroke-width="{bold}"' if bold else '') + '/>'


def save(name, body, box=None):
    b = box or BOX[{'endplates_L': 'side_L', 'endplates_R': 'side_R'}.get(name, name.split('.')[0])]; open(os.path.join(H, name + '.svg'), 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{b[0]} {b[1]} {b[2]} {b[3]}">' + ''.join(body) + '</svg>')


def poly(P, f, extra=''): return f'<path d="M{"L".join("%.1f,%.1f" % (p[0], p[1]) for p in P)}Z" fill="{f}" {extra}/>'
def rect(x, y, w, h, f, extra=''): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}" {extra}/>'
def flip(a): return '<g transform="scale(-1,1)">' + ''.join(a) + '</g>'


# ------------------------------------------------------------------ marks
V_LOGO = [([(0, 0), (.62, 0), (1.22, .62), (.98, 1), (.52, 1)], RED), ([(1.84, 0), (2.42, 0), (1.92, 1), (1.46, 1), (1.22, .62)], VB), ([(1.22, .62), (1.46, 1), (.98, 1)], VD)]


def extra_marks():
    """Marks set as own drawings or in a close font: (width, svg) in units of the mark height."""
    t = lambda s, w, x=0, y=1, size=1.36, wt=800, more='': word(s, x, y, size/1.40, w, 'currentColor', wt, 'italic' in more, .05 if 'Black' in more else 0)
    cw = [[(.30, 0), (.80, 0), (.68, .25), (.43, .25), (.27, .5), (.42, .75), (.62, .75), (.70, 1), (.30, 1), (0, .5)], [(.94, 0), (1.10, 0), (1.10, .22), (.80, .60), (.72, .40)],
          [(1.25, 0), (1.43, 0), (1.43, .22), (.90, 1), (.74, 1), (.74, .80)], [(1.58, 0), (1.76, 0), (1.76, .22), (1.24, 1), (1.07, 1), (1.07, .80)]]
    P = lambda i: 'M' + 'L'.join('%.3f,%.3f' % p for p in cw[i]) + 'Z'
    return {
        'cw': (1.76, lambda f, g: ''.join(f'<path d="{P(i)}" fill="{(g or f) if i == 0 else f}"/>' for i in range(4))),
        'vlogo': (2.42, lambda f, g: f'<path d="M-.16,-.09 L2.6,-.09 L2.02,1.09 L.44,1.09 Z M.74,-.09 L1.72,-.09 L1.22,.44 Z" fill="{W}" fill-rule="evenodd"/>' + ''.join(poly(p, c) for p, c in V_LOGO)),
        'vlogo_w': (2.42, lambda f, g: ''.join(poly(p, f) for p, _ in V_LOGO[:2])),
        'servicenow': (9.2, lambda f, g: f'<g fill="{f}">{t("servicenow", 9.2, y=1, size=1.92, wt=600)}</g>'), 'elemis': (6.6, lambda f, g: f'<g fill="{f}">{t("ELEMIS", 6.6, size=1.40, wt=600)}</g>'),
        'public': (6.1, lambda f, g: f'<g fill="{f}"><circle cx=".36" cy=".32" r=".46"/><circle cx=".14" cy="1.0" r=".21"/>{t("public", 5.0, x=1.1, y=.9, size=1.42, wt=600)}</g>'),
        'publiccom': (8.4, lambda f, g: f'<g fill="{f}"><circle cx=".42" cy=".34" r=".40"/><circle cx=".30" cy="1.0" r=".19"/>{t("public.com", 7.2, x=1.1, y=.9, size=1.3, wt=800)}</g>'),
        'breitling': (7.4, lambda f, g: f'<g fill="{f}">{t("BREITLING", 5.9, x=1.5, wt=700)}<path d="M.15,0 H.7 A.27,.27 0 0 1 .8,.48 A.28,.28 0 0 1 .7,1 H.15 Z M.32,.16 V.42 H.62 A.13,.13 0 0 0 .62,.16 Z M.32,.58 V.84 H.66 A.13,.13 0 0 0 .66,.58 Z" fill-rule="evenodd"/></g>'),
        'cognition': (5.7, lambda f, g: f'<g fill="{f}">' + ''.join(f'<circle cx="{.5+.31*math.cos(a):.3f}" cy="{.55+.31*math.sin(a):.3f}" r=".19"/>' for a in np.arange(6)*math.pi/3) + t('Cognition', 4.4, x=1.3, y=.93, size=1.18, wt=700) + '</g>'),
        'netapp': (4.9, lambda f, g: f'<g fill="{f}">{t("NetApp", 4.9, wt=800)}</g>'), 'zscaler': (4.6, lambda f, g: f'<g fill="{f}">{t("zscaler", 4.6, size=1.34, wt=800, more="font-style=%sitalic%s" % (chr(34), chr(34)))}</g>'),
        'pirelli': (5.0, lambda f, g: f'<g fill="{f}"><path d="M0,0 H5 V.2 H.95 A.3,.3 0 0 1 .7,.66 H.28 V1 H0 Z M.28,.2 V.48 H.6 A.13,.14 0 0 0 .6,.2 Z" fill-rule="evenodd"/>' + t('IRELLI', 3.85, x=1.12, size=.98, wt=900, more=f'font-family="Arial Black" stroke="{f}" stroke-width=".03"') + '</g>'),
        'ondas': (9.0, lambda f, g: f'<g fill="{f}">{t("ONDAS", 6.6, wt=500)}<path d="M8.2,-.3 L8.36,.42 L9,.5 L8.36,.58 L8.2,1.3 L8.04,.58 L7.4,.5 L8.04,.42 Z"/></g>'),
        'fia': (2.0, lambda f, g: f'<ellipse cx="1" cy=".5" rx=".96" ry=".47" fill="none" stroke="{f}" stroke-width=".05"/><g fill="{f}">{t("FIA", 1.25, x=.38, y=.72, size=.62, wt=900, more="font-family=%sArial Black%s" % (chr(34), chr(34)))}</g>'),
        'acura_logo': (1.12, lambda f, g: f'<path d="M.56,0 C.95,0 1.12,.12 1.12,.5 C1.12,.88 .95,1 .56,1 C.17,1 0,.88 0,.5 C0,.12 .17,0 .56,0 Z M.56,.045 C.22,.045 .045,.15 .045,.5 C.045,.85 .22,.955 .56,.955 C.90,.955 1.075,.85 1.075,.5 C1.075,.15 .90,.045 .56,.045 Z M.51,.10 L.51,.36 L.38,.90 L.24,.84 Z M.61,.10 L.61,.36 L.74,.90 L.88,.84 Z M.46,.62 H.66 V.72 H.44 Z" fill="{f}" fill-rule="evenodd"/>'),
        'tiktok': (4.9, lambda f, g: f'<g fill="{f}"><path d="M.46,0 H.66 C.68,.2 .8,.3 .98,.32 V.52 C.84,.52 .74,.47 .66,.42 V.72 A.33,.33 0 1 1 .4,.40 V.61 A.13,.13 0 1 0 .46,.72 Z"/>{t("TikTok", 3.6, x=1.2, y=.92, size=1.16, wt=800)}</g>'),
        'valhalla': (6.4, lambda f, g: f'<g fill="{f}">{t("VALHALLA", 6.4, wt=500)}{t("ASTON MARTIN", 3.9, x=1.25, y=-.28, size=.60, wt=600)}</g>'),
        'air': (2.9, lambda f, g: f'<g fill="{f}">{t("Ai.R", 2.9, wt=600)}</g>'),
        'celsius_c': (1.9, lambda f, g: f'<path d="M1.86,.02 H.90 A.62,.50 0 0 0 .90,1 H1.55 C1.72,1 1.80,.92 1.80,.80 H1.02 A.38,.30 0 0 1 1.02,.24 H1.66 C1.78,.24 1.86,.16 1.86,.02 Z M0,.02 A.17,.15 0 0 1 .40,.02 A.17,.15 0 0 1 0,.02 Z M.10,.02 A.10,.08 0 0 0 .30,.02 A.10,.08 0 0 0 .10,.02 Z" fill="{f}" fill-rule="evenodd"/>'),
        'celsius_w': (7.4, lambda f, g: f'<g fill="{f}">{t("CELSIUS", 7.4, wt=900, more="Black")}</g>'), 'acura_w': (5.4, lambda f, g: f'<g fill="{f}">{t("ACURA", 5.4, wt=800)}</g>'),
        'eight': (4.7, lambda f, g: f'<g fill="{f}">{t("EIGHT", 4.7, wt=800)}</g>'), 'sleep': (4.7, lambda f, g: f'<g fill="{f}">{t("SLEEP", 4.7, wt=800)}</g>'),
        'valhalla_w': (6.4, lambda f, g: f'<g fill="{f}">{t("VALHALLA", 6.4, wt=700)}</g>'), 'aston_w': (9.2, lambda f, g: f'<g fill="{f}">{t("ASTON MARTIN", 9.2, wt=700)}</g>'), 'news': (4.6, lambda f, g: f'<g fill="{f}">{t("NEWS", 4.6, wt=800)}</g>'),
        'glen_w': (13., lambda f, g: f'<g fill="{f}">{t("GLENFIDDICH", 13., wt=700)}</g>'),
        'jcb': (2.3, lambda f, g: f'<rect x=".06" y=".065" width="2.18" height=".87" fill="{JY}"/><rect x=".2" y=".175" width="1.9" height=".65" fill="{K}"/><rect x=".27" y=".19" width=".25" height=".27" fill="{JY}"/><rect x=".345" y=".27" width=".10" height=".11" fill="{K}"/>'
                '<path d="M.60,.20 H.80 V.60 Q.80,.80 .62,.80 H.40 Q.24,.80 .24,.62 V.56 H.44 Q.44,.63 .50,.63 H.55 Q.60,.63 .60,.57 Z M.98,.20 H1.42 V.41 H1.22 Q1.22,.37 1.18,.37 H1.08 Q1.04,.37 1.04,.42 V.58 Q1.04,.63 1.08,.63 H1.18 Q1.22,.63 1.22,.57 H1.42 V.80 H.98 Q.84,.80 .84,.66 V.34 Q.84,.20 .98,.20 Z '
                f'M1.47,.20 H1.92 Q2.04,.20 2.04,.32 V.42 Q2.04,.50 1.97,.50 Q2.04,.51 2.04,.58 V.68 Q2.04,.80 1.92,.80 H1.47 Z M1.66,.355 V.415 H1.88 V.355 Z M1.66,.585 V.645 H1.88 V.585 Z" fill="{W}" fill-rule="evenodd"/>'),
    }


EX = extra_marks()


SPLIT = {'pepper_i': ('pepperstone', lambda x: x < 1.2, 0, 1.1), 'pepper_w': ('pepperstone', lambda x: x > 1.2, 1.3, 4.77), 'bk8_w': ('bk8', lambda x: x < 1.67, 0, 1.66), 'cogn_i': ('cognizant', lambda x: x < 1.4, 0, 1.29), 'cogn_w': ('cognizant', lambda x: x > 1.4, 1.45, 4.13)}


def mark(name, f=W, g=None):
    if name in SPLIT: q, k, x0, w = SPLIT[name]; d = 'Z'.join(p for p in MK[q]['d'].split('Z') if p.strip() and k(max(float(v) for v in re.findall(r'-?\d*\.?\d+', p)[::2]))) + 'Z'; return w, f'<path transform="translate({-x0},0)" d="{d}" fill="{f}" fill-rule="evenodd"/>'
    if name in EX: return EX[name][0], re.sub(r'fill="currentColor"( stroke="currentColor")?', lambda m: f'fill="{W if name == "jcb" else f}"' + (f' stroke="{f}"' if m[1] else ''), EX[name][1](f, g))
    if name == 'bk8': return MK[name]['w']-.33, f'<path transform="matrix(1,0,.33,1,-.33,0)" d="{MK[name]["d"]}" fill="{f}" fill-rule="evenodd"/>'      # the traced photo leaned
    return MK[name]['w'], f'<path d="{MK[name]["d"]}" fill="{f}" fill-rule="evenodd"/>'


def quad(name, x0, y0t, y0b, x1, y1t, y1b, f=W, g=None, box=False):
    """Mark between a left edge (x0, top, bottom) and a right edge (x1, top, bottom)."""
    w, s = mark(name, f, g); h = ((y0b-y0t) + (y1b-y1t))/2; c = ((y1t+y1b) - (y0t+y0b))/2
    return f'<g transform="matrix({(x1-x0)/w:.5f},{c/w:.5f},0,{h:.4f},{x0},{(y0t+y0b)/2-h/2:.2f})">{s}</g>'


def quadR(name, x0, y0t, y0b, x1, y1t, y1b, f=W, g=None): return quad(name, -x1, y1t, y1b, -x0, y0t, y0b, f, g)


def lay(name, x, y, h, ang, f=W, g=None, w=None, anchor=.5):
    """Mark centred at x, y with cap height h, turned by ang degrees clockwise; w stretches it to a width."""
    a, s = mark(name, f, g); sx = (w or a*h)/a; return f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang:.1f}) translate({-anchor*a*sx:.2f},{-h/2:.2f}) scale({sx:.4f},{h:.4f})">{s}</g>'




# ------------------------------------------------------------------ halftone: diamonds on a staggered lattice, share of ink d(x, y)
def tone(box, dx, dy, d, f, clip=None):
    x0, y0, x1, y1 = box; P = []; j = 0; y = y0
    while y <= y1:
        x = x0 + (dx/2 if j % 2 else 0)
        while x <= x1:
            v = min(1., max(0., float(d(x, y))))
            if v > .012: k = math.sqrt(v); a, b = dx/2*k*(1.02 if v > .995 else 1), dy/2*k*(1.02 if v > .995 else 1); P.append(f'M{x-a:.1f},{y:.1f}L{x:.1f},{y-b:.1f}L{x+a:.1f},{y:.1f}L{x:.1f},{y+b:.1f}Z')
            x += dx
        y += dy/2; j += 1
    return f'<path d="{"".join(P)}" fill="{f}" {clip or ""}/>'


ip = lambda t: (lambda v, P=np.array(t, float): np.interp(v, P[:, 0], P[:, 1]))
c01 = lambda v: min(1., max(0., v))
trk = lambda n, i: [(p[0], p[i]) for p in SP['body']['tracks'][n]]


# ================================================================== side view
TOP = trk('top', 2); edge_g = ip(TOP)                                              # white to green line
LOW = [(1147, 579), (1160, 572), (1185, 562), (1216, 552), (1258, 540), (1300, 529), (1340, 520), (1378, 517), (1421, 521), (1445, 532), (1469, 548), (1487, 563), (1505, 576), (1523, 585), (1541, 591), (1580, 600), (1650, 600), (1700, 592), (1800, 574), (1900, 551), (2000, 527), (2100, 503), (2200, 479), (2300, 455), (2400, 433), (2500, 416), (2600, 403), (2700, 395), (2900, 385)]      # up to x 1541: outline of the BOSS panel in the pit photo


def smooth(P, x):
    """Monotone cubic through the points (no overshoot)."""
    X, Z = np.array(P, float).T; h = np.diff(X); d = np.diff(Z)/h; m = np.r_[d[0], [0 if a*b <= 0 else 2*a*b/(a+b) for a, b in zip(d[:-1], d[1:])], d[-1]]; i = np.clip(np.searchsorted(X, x) - 1, 0, len(h)-1); t = (x-X[i])/h[i]
    return (2*t**3-3*t**2+1)*Z[i] + (t**3-2*t**2+t)*h[i]*m[i] + (3*t**2-2*t**3)*Z[i+1] + (t**3-t**2)*h[i]*m[i+1]


LOW = [(float(x), float(smooth(LOW, x))) for x in np.arange(1147, 2900, 4.)]
edge_w = ip(LOW)                                                                   # white to black line on the shoulder
FLK = [(880, 560), (960, 548), (1050, 517), (1150, 487), (1250, 456), (1350, 428), (1450, 402), (1550, 377), (1700, 347), (1850, 322), (2000, 306), (2300, 285)]; edge_f = ip(FLK)
FIN = [(2385, 893), (2450, 873), (2600, 822), (2800, 768), (3000, 718), (3200, 672), (3400, 628)]; edge_n = ip(FIN)
CHB = [(-1300, 0), (120, 0), (150, 440), (292, 428), (534, 410), (758, 380), (883, 350), (950, 342), (1083, 300), (1176, 298), (1320, 232)]


def side_fields():
    a = [rect(-1300, -1200, 5700, 1200, G)]
    a.append(poly([(-1300, -1200), (980, -1200), (980, -640), (1090, -612), (1150, -590), (1150, 0), (-1300, 0)], W))                                          # nose and survival cell
    a.append(tone((880, -650, 1150, -575), 20, 22, lambda x, y: c01((x-900)/170 + (-600-y)/160), G))
    a.append(poly([(900, -1200), (1950, -1200), (1950, -900), (900, -900)], K))
    # nose: black, diamond lattice, white; black keel below
    xs = ip([(-560, -500), (-520, -535), (-490, -560), (-440, -640), (-395, -760), (-365, -900), (-330, -1010), (-200, -1100)]); yl = ip([(-900, -365), (-640, -400), (-500, -428), (-400, -440), (-200, -444), (0, -442), (150, -432)])
    a.append(poly([(-1300, -1200), (-540, -1200), (-540, -520), (-560, -490), (-640, -440), (-760, -395), (-900, -365), (-1010, -330), (-1100, -200), (-1300, 0)], K))
    a.append(tone((-1050, -580, -260, -320), 27, 27, lambda x, y: 1.06 - (x-xs(y))/265 if x > xs(y)-30 else 0, K))
    a.append(poly([(-1300, 0)] + [(x, yl(x)) for x in range(-1010, 160, 20)] + [(160, 0)], K))
    # chassis side: dark diamond band around the wings mark
    yc = ip([(150, -430), (420, -440), (560, -478), (950, -472), (1100, -442), (1250, -402), (1400, -367), (1600, -336), (1800, -312), (2050, -300)]); up = ip([(150, 115), (560, 70), (1100, 50), (1250, 38), (1600, 20), (1900, 6)]); dn = ip([(150, 400), (440, 300), (560, 125), (1000, 105), (1250, 58), (1600, 44), (1900, 26)])
    band = lambda x, y: (c01(1.22 - (yc(x)-y)/up(x)) if y < yc(x) else c01(1.3 - (y-yc(x))/dn(x)))*c01((x-120)/90)
    under = [(x, -edge_f(x)) for x in range(880, 2060, 20)]
    a.append(tone((120, -560, 1000, -330), 17, 22, band, K))
    # lower flank and everything under the shoulder line: black
    a.append(poly([(940, -640), (1060, -606), (1147, -580)] + [(x, -edge_w(x)) for x in range(1150, 2900, 4)] + [(2900, -441), (3460, -441), (3460, 0), (940, 0)], K))
    # white undercut that fades into black
    a.append('<defs><linearGradient id="fv" x1="0" y1="-278" x2="0" y2="-224" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#0d0f11" stop-opacity="0"/><stop offset="1" stop-color="#0d0f11"/></linearGradient>'
             '<linearGradient id="fh" x1="1480" y1="0" x2="2020" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#0d0f11" stop-opacity="0"/><stop offset="1" stop-color="#0d0f11"/></linearGradient>'
             '<clipPath id="uc"><path d="M' + 'L'.join(f'{x:.0f},{y:.1f}' for x, y in under + [(2060, -205), (880, -205)]) + 'Z"/></clipPath></defs>')
    a.append(poly(under + [(2060, -205), (880, -205)], W)); a.append(tone((880, -560, 2060, -290), 20, 24, band, K, 'clip-path="url(#uc)"'))
    a.append(rect(880, -278, 1190, 80, 'url(#fv)')); a.append(poly([(1480, -edge_f(1480)-2)] + [(x, -edge_f(x)-2) for x in range(1500, 2060, 20)] + [(2070, -200), (1480, -200)], 'url(#fh)'))
    a.append(poly([(x, -z) for x, z in CHB if x >= 150] + [(1320, 0), (150, 0)], K))
    # shoulder band: white, dark diamonds towards the flank, green ones towards the cover
    a.append(poly([(1147, -580), (1194, -622), (1240, -652)] + [(x, -edge_g(x)) for x in range(1250, 2900, 10)] + [(x, -edge_w(x)) for x in range(2900, 1147, -4)], W))
    a.append(tone((1680, -620, 2800, -380), 21, 17, lambda x, y: .95*c01(1.02 - (-y-edge_w(x))/max(8, min(40, (x-1660)/9))) if -edge_g(x) < y else 0, K))
    a.append(poly([(1150, -577)] + [(x, -edge_w(x)) for x in range(1154, 2900, 4)] + [(2900, -380), (2600, -385), (2000, -500), (1700, -570), (1580, -580), (1500, -560), (1440, -505), (1390, -490), (1330, -495), (1250, -530)], K))
    a.append(poly([(1078, -575), (1147, -580), (1170, -587), (1194, -596), (1239, -616), (1261, -628), (1290, -640), (1316, -652), (1316, -700), (1130, -700), (1078, -640)], K))
    # cover: black spine, white fin with diamonds
    a.append(poly([(1700, -1200), (3400, -1200), (3400, -edge_n(3400))] + [(x, -edge_n(x)) for x in range(3390, 2384, -15)] + [(2300, -880), (2100, -852), (1955, -835), (1700, -835)], K))
    a.append(poly([(2400, -1200), (3400, -1200)] + [(x, -edge_n(x)) for x in range(3400, 2399, -10)], W))
    fs = ip([(-1010, 2580), (-925, 2550), (-895, 2430), (-860, 2395), (-840, 2385)]); fl = ip([(-1010, 560), (-930, 620), (-900, 540), (-880, 380), (-862, 230), (-848, 120), (-834, 60), (-820, 50)])
    fin = lambda x, y: (1.03 - (x-fs(y))/fl(y) if y > -1200 else 1) if y < -818 else 0
    low = lambda x, y: .75*c01((x-2940)/330)*c01((y + edge_n(x) + 92)/75)
    a.append(tone((2390, -1030, 3400, -600), 13, 14, lambda x, y: max(fin(x, y), low(x, y)) if y < -edge_n(x)+4 else 0, K))
    a.append(poly([(2390, -1200), (2560, -1200), (2560, -930), (2460, -915), (2415, -885), (2388, -896)], K))
    a.append(poly([(1955, -835), (2100, -852), (2300, -880), (2385, -893), (2450, -873), (2460, -860), (2380, -800), (1955, -800)], G))
    z0, z1 = SP['cooling_slot']['z']; x0, x1 = SP['cooling_slot']['x']; a.append(f'<rect x="{x0-8}" y="{-z1-2}" width="{x1-x0+10}" height="{z1-z0+4}" rx="16" fill="{K}"/>')
    return a


def side_marks(q):
    R = q is quadR; s = [q('pepperstone', 398, -621, -561, 858, -624, -564, K), poly([(-545, -499), (-715, -499), (-715, -474), (-545, -474)] if R else [(545, -499), (715, -499), (715, -474), (545, -474)], G), q('wings', 440, -512, -430, 823, -513, -431, W),
        q('boss', 1260, -615, -562, 1463, -608, -556, K), q('aramco', 1550, -600, -468, 2392, -421, -293), q('proforce', 2462, -379, -301, 2785, -321, -243),
        q('cohere', 1515, -721, -652, 1930, -713, -644), q('puma', 1976, -816, -766, 2038, -816, -766), q('maaden', 2115, -792, -737, 2610, -769, -725), q('maaden_logo', 2308, -876, -806, 2438, -870, -800),
        q('coreweave', 1972, -890, -839, 2296, -919, -869), q('acura', 2728, -625, -582, 3150, -619, -576),
        q('krown', 1437, -241, -190, 1562, -238, -187), q('hrc', 1597, -214, -182, 1688, -212, -180), q('daiso', 1720, -233, -181, 1868, -231, -179), q('atlas', 1876, -240, -186, 2090, -237, -183), q('ukg', 2106, -231, -192, 2192, -230, -191),
        q('cw', 2795, -828, -766, 2908, -827, -765, K, B), q('coreweave', 2934, -816, -768, 3236, -813, -765, K),
        q('coinpayments', -1068, -307, -260, -738, -384, -337), q('fia', -440, -432, -376, -330, -434, -378)]
    s.append(f'<path d="M{-2446 if R else 2806},{-364 if R else -276}v28m-14,-14h28" stroke="#2f7de1" stroke-width="5" fill="none"/>')
    if R: s += [quad('vlogo', -3172, -536, -471, -3038, -536, -471), quad('valvoline', -3034, -517, -470, -2708, -520, -472)]      # the red and blue V stands before the word on both sides
    else: s += [quad('vlogo', 2708, -539, -474, 2842, -539, -474), quad('valvoline', 2846, -520, -472, 3172, -517, -470)]
    return s


side = side_fields(); save('side_L', side + side_marks(quad)); save('side_R', [flip(side)] + side_marks(quadR))
wall = side + [poly([(1084, -1200), (2600, -1200), (2600, 0), (1084, 0)], G), poly([(1084, -640), (1190, -610), (1250, -560), (1250, 0), (1084, 0)], K)]      # the cell's side wall behind the inlet lip: green, without the marks of the sidepod in front of it
fw = lambda q: side_marks(q)[:3] + side_marks(q)[19:21]; save('side_L.chassis', wall + fw(quad)); save('side_R.chassis', [flip(wall)] + fw(quadR))


# ================================================================== top view (x, y): nose left, car's left at the bottom
def ysurf(x, z, names=('foot', 'under', 'lip_in', 'lip_mid', 'lip_out', 'flank', 'edge', 'crest', 'top', 'top_in')):
    P = [(np.interp(x, [p[0] for p in SP['body']['tracks'][n]], [p[2] for p in SP['body']['tracks'][n]]), np.interp(x, [p[0] for p in SP['body']['tracks'][n]], [p[1] for p in SP['body']['tracks'][n]])) for n in names[4:]]
    P.sort(); return float(np.interp(z, [p[0] for p in P], [p[1] for p in P]))


yw = ip([(x, ysurf(x, float(edge_w(x)))) for x in range(1165, 2910, 20)]); yg = ip([(1080, 262), (1300, 350), (1400, 362), (1562, 380), (1643, 400), (1690, 403), (1770, 395), (1849, 384), (1902, 394), (1949, 402), (2004, 406), (2080, 403)] + [q for q in trk('top', 1) if q[0] > 2085])
spine = ip([(1640, 168), (1860, 160), (1955, 158), (2100, 128), (2250, 82), (2385, 24), (2450, 8), (3400, 4)])


def top_fields():
    a = [rect(-1300, -1000, 5700, 2000, G)]
    for s in (1, -1):                                                          # one side at a time, y = s*|y|
        P = lambda L: [(x, s*y) for x, y in L]
        a.append(poly(P([(1080, 252)] + [(x, float(yg(x))) for x in range(1100, 2900, 12)] + [(2900, 1000), (900, 1000), (900, 252)]), W))
        a.append(poly(P([(900, 262), (1141, 277), (1250, 306), (1303, 317), (1303, 520), (1305, 587), (1273, 613), (1261, 624), (1239, 634), (1194, 625), (1147, 609), (1130, 640), (1110, 760), (900, 760)]), K))
        a.append(poly(P([(1000, 640), (1147, 612), (1190, 642), (1240, 672), (1300, 692), (1380, 709), (1480, 714), (1600, 709)] + [(x, float(yw(x))+34) for x in range(1700, 2900, 20)] + [(3460, 180), (3460, 1000), (1000, 1000)]), K))
        a.append(tone((1690, 330, 2900, 720) if s > 0 else (1690, -720, 2900, -330), 25, 21, lambda x, y: c01(.95 - (yw(x)-abs(y))/max(20, min(125, (x-1600)*.32)))*c01((x-1660)/80) if yg(x) < abs(y) else 0, K))
        a.append(poly(P([(2900, float(yg(2900))), (3460, 150), (3460, 1000), (2900, 1000)]), K))
        a.append(poly(P([(1640, 0), (1640, 168)] + [(x, float(spine(x))) for x in range(1660, 2460, 20)] + [(2460, 0)]), K))
        a.append(poly(P([(1395, 168), (1480, 168), (1480, 272), (1395, 272)]), K))
    # nose and chassis top
    a.append(poly([(-1300, -400), (1078, -400), (1078, 400), (-1300, 400)], W))
    for s in (1, -1): a.append(poly([(880, s*268), (1078, s*268), (1078, s*400), (880, s*400)], K))                     # inlet lip
    for s in (1, -1):
        a.append(poly([(1142, s*100), (1500, s*100), (1500, s*335), (1316, s*335), (1316, s*318), (1250, s*306), (1141, s*277)], G)); a.append(poly([(1070, s*100), (1143, s*100), (1141, s*250), (1128, s*268), (1120, s*335), (1070, s*335)], K))
        o = SP['chassis']['opening']['half_width']; a.append(poly([(1070, 0)] + [(x, s*(y-1.5)) for x, y in [(1070, 188)] + [q for q in o if q[0] >= 1130 and q[0] < 1700]] + [(1700, s*146), (1700, 0)], K))      # inside of the opening
    xs = lambda y: -546 + 40*c01((abs(y)-60)/50)*0
    def nose(x, y):
        if abs(y) < (x+446)*.62 and x > -446: return 0
        return 1.06 - (x+540)/250 if x > -560 else 1
    a.append(poly([(-1300, -400), (-540, -400), (-540, 400), (-1300, 400)], K)); a.append(tone((-545, -140, -230, 140), 27, 27, nose, K))
    a.append(f'<path d="M-1052,-104 C-1150,-96 -1212,-56 -1212,0 C-1212,56 -1150,96 -1052,104 C-1096,78 -1122,42 -1122,0 C-1122,-42 -1096,-78 -1052,-104Z" fill="{B}"/>')
    # cowl
    # black behind a border of white diamonds (lattice 19.4 x 35 mm, read in the T-camera picture), with a white wedge down each side
    a.append(poly([(744, -172), (772, -176), (808, -186), (862, -212), (896, -262), (1080, -300), (1080, 300), (896, 262), (862, 212), (808, 186), (772, 176), (744, 172)], K))
    for x, k, half, step in ((735, .97, 0, 1), (752.5, .925, 1, 1), (770, .83, 0, 1), (787.5, .70, 1, 1), (805, .66, 0, 2)):
        for i in range(-10, 11):
            y = 19.4*(i + (.5 if half == 0 else 0)); ok = abs(y) < 176 + max(0, x-772)*.3
            if step == 2: ok = ok and round(abs(y)/19.4 - 1.5) % 2 == 0
            if ok: q, r = 17.5*k, 9.7*k; a.append(f'<path d="M{x-q:.1f},{y:.1f}L{x:.1f},{y-r:.1f}L{x+q:.1f},{y:.1f}L{x:.1f},{y+r:.1f}Z" fill="{W}"/>')
    return a


def tc(n, f=W):
    """Mark of the T-camera picture on a surface that faces up."""
    return f'<g transform="matrix({",".join(str(v) for v in TC[n]["m"])})">{mark(TC[n]["mark"], f)[1]}</g>'


def top_marks():
    f = lambda n, x, h, y=0, w=None, c=W, g=None: lay(n, x, y, h, 90, c, g, w)                     # read from the front: letter tops point rearward
    r = lambda n, x, y, h, w=None, c=W, g=None: lay(n, x, y, h, -90, c, g, w)                      # read by the driver: letter tops point forward
    s = [f('cw', -1186, 44, w=92), poly([(-1093, -34), (-1078, -34), (-1078, 34), (-1093, 34)], G), f('wings', -1086, 38, w=158), f('valvoline', -1010, 21, w=150), f('vlogo', -954, 64, w=166), f('pirelli', -872, 33, w=170), f('netapp', -814, 34, w=178), f('xerox', -738, 38, w=182), f('zscaler_logo', -622, 34), f('zscaler', -673, 34, w=182), f('nxe', -550, 60, w=182),
         poly([(-433, 0), (-392, 31), (-352, 0), (-392, -31)], B), f('ondas', -328, 23, w=190, c=K), f('acura_logo', -210, 134, w=146, c=K)]
    for n, w in (('14', 214), ('18', 206)):
        s.append(f'<g data-driver="{n}" transform="translate(-30,0) rotate(90)">{word(n, -w/2, 0, 156, w, B, 800, 0, .05)}</g>')
    s += [f('maaden', 222, 30, w=200, c=K), f('maaden_logo', 262, 38, c=K), f'<circle cx="396" cy="0" r="20" fill="{K}"/>', f('cognizant', 580, 48, w=306, c=K),
          '<g transform="translate(640,128) rotate(90)"><path d="M-34,0A34,34 0 0 1 34,0Z" fill="#d8232a"/><path d="M-34,0A34,34 0 0 0 34,0Z" fill="#f2c500"/><path d="M-12,-14h24v24h-24z" fill="#e8ebec" opacity=".8"/></g>',
          *(tc(n) for n in ('cw', 'coreweave', 'air'))]
    for k in (1, -1):                                                          # cockpit sides: dark patches, then the marks where the T-camera shows them
        B_ = lambda x0, x1, y0, y1, e='': poly([(x0, k*y0), (x1, k*y0), (x1, k*y1), (x0, k*y1)], K, e); q = '_L' if k > 0 else '_R'
        s += [B_(1178, 1222, 210, 260), B_(1218, 1239, 178, 300), B_(1301, 1325, 176, 296) if k > 0 else B_(1303, 1329, 184, 312)] + [tc(n + q) for n in ('celsius_c', 'celsius_w', 'stag', 'glen_w', 'jcb')] + ([tc('aramco_L')] if k > 0 else [tc('vlogo_w_R'), tc('valvoline_R')])
        L = [(1141, 203), (1181, 212), (1227, 223), (1262, 230), (1290, 233), (1340, 240), (1400, 236)]; s.append('<path d="M' + 'L'.join(f'{x},{k*y}' for x, y in L) + '" fill="none" stroke="#070909" stroke-width="2.6"/>'); s.append(f'<circle cx="1322" cy="{k*243}" r="3.6" fill="#8d9391"/>')      # joint of the head padding and its screw
    return s


save('top', top_fields() + top_marks())

# ---- top of the sidepod, traced in the pit photo of car 18 on this car's surface and checked in the T-camera pictures of both cars
PM = json.load(open(os.path.join(H, 'pod_marks.json'))); xy = lambda L: [(p[0], p[1]) for p in L]
for sd, q in ((1, 'L'), (-1, 'R')):
    P = lambda L: [(x, sd*y) for x, y in L]; D = lambda L: 'M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in L); zg = [(1303, 380)] + [v for v in xy(PM['zig'][0]) if v[0] > 1303 and v[1] > 366]; zg = [(x, y + 24*c01((x-1870)/170)) for x, y in zg]; zg = [v for i, v in enumerate(zg) if i == 0 or v[0] > max(w[0] for w in zg[:i])]
    b = [poly(P([(1303, 296), (1430, 296), (1470, 352), (2080, 362), (2080, 400), (1950, 440), (1880, 500), (1303, 500)]), W), poly(P([(1303, 296), (1430, 296), (1470, 352), (2080, 362)] [::-1] + zg + [(2080, 403)]), G)]
    b += [poly(P([(max(1303, x), y) for x, y in xy(c)]), G) for c in PM['cells'] if max(v[0] for v in c) > 1308]
    b.append(poly(P([(1096, 290), (1303, 290), (1303, 520), (1305, 587), (1273, 613), (1261, 624), (1239, 634), (1194, 625), (1147, 608), (1096, 585)]), K))
    off = 0 if sd > 0 else -1083                                               # the panel reads from the front on both sides, so the right one is the same drawing moved across
    b += [f'<path d="{D([(x, y + off) for x, y in xy(l)])}" fill="none" stroke="{K}" stroke-width="5.6" stroke-linejoin="round"/>' for l in PM['letters']]
    b += [f'<path d="{D(P(xy(PM["seamT"][0]) + [(1348, 507)]))}" fill="none" stroke="#7f8587" stroke-width="1.3"/>', f'<path d="{D(P(xy(PM["seam"][0])[:3]))}" fill="none" stroke="#7f8587" stroke-width="1.3"/>']
    for x, y in xy(PM['screwT'][0]): b.append(f'<circle cx="{x}" cy="{sd*y}" r="4.2" fill="#8b9092"/><circle cx="{x}" cy="{sd*y}" r="2" fill="#55595b"/>')
    save('decal_pod_' + q, b, (1080, 280 if sd > 0 else -640, 1010, 360))


# ================================================================== front wing
def band_mark(n, x0, y0, x1, y1, h, f=W, side=1, g=None):
    """Mark along the swept wing. Points are given for the car's left; both sides read from the car's right to its left."""
    A, Z = ((x0, y0), (x1, y1)) if side > 0 else ((x1, -y1), (x0, -y0)); L = math.hypot(Z[0]-A[0], Z[1]-A[1]); ang = math.degrees(math.atan2(Z[1]-A[1], Z[0]-A[0])); return lay(n, (A[0]+Z[0])/2, (A[1]+Z[1])/2, h, ang, f, g, L)


for i, body in ((0, lambda s: [band_mark('cw', -1112, 140, -1082, 238, 58, side=s) if s > 0 else band_mark('cw', -990, 476, -958, 566, 52, side=s), band_mark('coreweave', -1074, 262, -978, 566, 46, side=s) if s > 0 else band_mark('coreweave', -1112, 140, -1006, 452, 46, side=s)]),
                (1, lambda s: [band_mark('cognizant', -890, 176, -768, 560, 72, side=s)]), (2, lambda s: [band_mark('aramco', -762, 134, -588, 566, 80, side=s)])):
    save(f'top.fw{i}*', [rect(-1300, -1000, 1000, 2000, K)] + body(1) + body(-1))
fe = [rect(-1300, -600, 1000, 600, K), poly([(-1010, -110), (-985, -218), (-945, -272), (-872, -316), (-800, -338), (-720, -350), (-604, -360), (-486, -360), (-446, -262), (-428, -110)], G)]
st = lambda k: [lay('stag', -556*k, -266, 206, 0)]
save('side_R.fw_endplate_L', [rect(300, -600, 1000, 600, K), lay('maaden', 700, -240, 30, 0), lay('maaden_logo', 700, -286, 40, 0)]); save('side_L.fw_endplate_R', [rect(-1300, -600, 1000, 600, K), lay('maaden', -700, -240, 30, 0), lay('maaden_logo', -700, -286, 40, 0)])
save('side_L.fw_footplate_L', [rect(-1300, -600, 1000, 600, K), quad('glenfiddich', -880, -144, -113, -402, -138, -103)]); save('side_R.fw_footplate_R', [rect(300, -600, 1000, 600, K), quadR('glenfiddich', -880, -144, -113, -402, -138, -103)])
for s, n in ((1, 'L'), (-1, 'R')): save(f'top.fw_diveplane_{n}', [rect(-1300, -1000, 1000, 2000, K), lay('stag', -752, 748*s, 108, 90)])

# ================================================================== rear wing
rwt = [rect(3400, -1000, 1000, 2000, K), rect(3800, -506, 190, 1012, FB), lay('aramco', 3898, 0, 166, 90, W, None, 952)]
save('top.rw[12]', rwt); save('top.rw0', [rect(3400, -1000, 1000, 2000, K)])
save('rear.rw[12]', [rect(-1000, -1200, 2000, 1200, K), quad('vlogo', -478, -921, -840, -290, -921, -840), quad('valvoline', -248, -920, -838, 462, -920, -838)]); save('rear.rw0', [rect(-1000, -1200, 2000, 1200, K)])
ep = [rect(3400, -1200, 1000, 1200, K), poly([(3578, -908), (4112, -914), (4110, -760), (4088, -690), (4064, -537), (3702, -537), (3655, -640), (3592, -760)], G)]
em = lambda q: [q('coinbase', 3610, -897, -811, 4088, -903, -817), q('bk8', 3706, -734, -661, 4058, -730, -657), q('servicenow', 3718, -591, -554, 4046, -587, -550), q('elemis', 3893, -475, -451, 4040, -474, -450), q('publiccom', 3826, -424, -394, 4030, -424, -394)]
save('endplates_L', fe + st(1) + ep + em(quad)); save('endplates_R', [flip(fe)] + st(-1) + [flip(ep)] + em(quadR))      # one sheet: this name covers the front and the rear endplate
for v, n in (('side_R', 'L'), ('side_L', 'R')): save(f'{v}.rw_endplate_{n}', [rect(-4400 if n == 'L' else 3400, -1200, 1000, 1200, K)])

# ================================================================== halo
R_ = np.array(SP['halo']['ring_dx'], float); R_[:, 0] += XC; hw = ip([(q[0], q[1]) for q in SP['halo']['ring']])
C = np.vstack([R_[::-1], R_[1:]*[1, -1, 1]])[:, :2]; C = np.vstack([.5*((2*b) + (c-a)*t + (2*a-5*b+4*c-d)*t*t + (3*b-a-3*c+d)*t**3) for a, b, c, d in zip(np.vstack([C[:1], C[:-2]]), C[:-1], C[1:], np.vstack([C[2:], C[-1:]])) for t in np.linspace(0, 1, 10, endpoint=False)] + [C[-1:]]); d_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; S0 = d_[10*(len(R_)-1)]


def at(s, off=0):
    """Point on the hoop: s mm from the centre (+ = car's right, the driver's right), off = outward (forward). Returns x, y, direction in degrees."""
    q = lambda v: np.array([np.interp(v+S0, d_, C[:, 0]), np.interp(v+S0, d_, C[:, 1])]); p = q(s); t = q(s+14) - q(s-14); t /= np.linalg.norm(t); n = np.array([t[1], -t[0]]); p = p + n*off; return p[0], p[1], math.degrees(math.atan2(t[1], t[0]))


def line(s0, s1, off, w, f, n=60): return '<path d="M' + 'L'.join('%.1f,%.1f' % at(s, off(s))[:2] for s in np.linspace(s0, s1, n)) + f'" fill="none" stroke="{f}" stroke-width="{w}"/>'


edge_h = ip([(0, 13), (65, 12), (100, 7), (140, -2), (180, -6), (240, -7), (300, -5), (355, 0), (376, 14), (392, 40), (400, 75)]); sg = lambda s: float(edge_h(abs(s)))      # green to black border, from the T-camera picture
SE = 640; cut = lambda q: '<g clip-path="url(#be)"><defs><clipPath id="be"><rect x="500" y="-500" width="995" height="1000"/></clipPath></defs>' + q + '</g>'      # the black ends on a straight line across the hoop at x 1495 (T-camera and side photo)
h = [rect(500, -500, 1500, 1000, G), poly([at(s, sg(s))[:2] for s in np.linspace(-400, 400, 120)] + [at(s, 75)[:2] for s in np.linspace(405, SE, 30)] + [at(s, -120)[:2] for s in np.linspace(SE, -SE, 110)] + [at(s, 75)[:2] for s in np.linspace(-SE, -405, 30)], K), rect(500, -60, 372, 120, K)]
wl = lambda s: 12.5*(1-(abs(s)/250)**2) + 1.4
for a_ in np.arange(-240, 240, 6.): h.append('<path d="M' + 'L'.join('%.1f,%.1f' % at(v, sg(v))[:2] for v in (a_, a_+3, a_+6.5)) + f'" fill="none" stroke="{LY}" stroke-width="{wl(a_+3):.1f}"/>')
h[1] = cut(h[1]); save('top.halo', h); save('decal_hoop', [h[1]] + [q for q in h[3:] if 'stroke' in q], (1050, -350, 700, 700))
hs = [rect(500, -1200, 1500, 1200, G), poly([(500, -1200), (872, -1200), (872, -740), (884, -640), (500, -640)], K), poly([(1180, -1000), (1497, -1000), (1497, -811), (1484, -798), (1450, -782), (1435, -771), (1395, -740), (1395, -640), (1180, -640)], K)]
save('side_L.halo', hs); save('side_R.halo', [flip(hs)])
save('front.halo', [rect(-1000, -1200, 2000, 1200, G), rect(-40, -790, 80, 200, K), lay('wings', 0, -872, 16, 0, W, None, 74)])
save('rear.halo', [rect(-1000, -1200, 2000, 1200, K)])

# ================================================================== mirrors, boards, airbox, wheels, small parts
for s, n in ((1, 'L'), (-1, 'R')):
    m = np.array(TC['boss_M']['m']).reshape(3, 2); c = m[2] + m[0]*1.71 + m[1]*.5 + [2, -10]; u, v = m[0], m[1]
    if s < 0: u, v, c = np.array([-u[0], u[1]]), np.array([v[0], -v[1]]), c*[1, -1]
    save(f'top.mirror_{n}', [rect(500, -1000, 1000, 2000, G), rect(500, -471, 1000, 942, K), f'<g transform="matrix({u[0]:.3f},{u[1]:.3f},{v[0]:.3f},{v[1]:.3f},{(c-u*1.71-v*.5)[0]:.2f},{(c-u*1.71-v*.5)[1]:.2f})">{mark("boss")[1]}</g>']); save(f'front.mirror_{n}', [rect(-1000, -1200, 2000, 1200, G), rect(-471, -1200, 942, 1200, K), lay('boss', 556*s, -730, 36, 0, W, None, 118)])
    save(f'top.stay_{n}', [rect(500, -1000, 1000, 2000, K)] + [tc(m) for m in (('bk8_w', 'news') if s > 0 else ('cohere',))])
    q = quad if s > 0 else quadR; save(f'side_{n}.fw_pylon_{n}', [rect(-1300 if s > 0 else 300, -600, 1000, 600, K), q('eight', -1038, -171, -147, -952, -173, -149), q('sleep', -1039, -143, -119, -953, -145, -121)])
bd = [rect(500, -600, 1000, 600, K), rect(880, -226, 64, 34, '#b4b3ad', 'rx="8"'), rect(1092, -216, 56, 28, '#b4b3ad', 'rx="8"')]
save('side_L.board_L', bd + [quad('cognizant', 752, -281, -209, 1132, -285, -213)]); save('side_R.board_R', [flip(bd)] + [quadR('cognizant', 752, -281, -209, 1132, -285, -213)])
ab = [rect(1600, -1200, 800, 800, K)]; ear = lambda q: [q('cw', 1861, -1012, -919, 2024, -1012, -919)]
save('side_L.ear_L', ab + ear(quad)); save('side_R.ear_R', [flip(ab)] + ear(quadR))


def arc_letters(s, r, mid, step, size, f=W):
    out = []; W_ = [step*(.36 if c == '.' else .5 if c == 'I' else .8 if c in 'LFE' else 1.12 if c in 'CGOU' else 1) for c in s]; a = mid - sum(W_)/2
    for c, w in zip(s, W_): m = a + w/2; a += w; q = math.radians(w)*(r+size/3)*.90; out.append(f'<g transform="rotate({m:.2f}) translate(0,{-r})">{word(c, -q/2, 0, size/1.4, q, f, 800, 0, .06)}</g>')
    return ''.join(out)


def c_logo(a, r=163): return f'<g transform="rotate({a}) translate(0,{-r-14})"><path d="M14,-12 A18,17 0 1 0 14,12" fill="none" stroke="{W}" stroke-width="9"/><circle cx="-17" cy="-17" r="4" fill="{W}"/></g>'


wc = [rect(-240, -240, 480, 480, K)] + [arc_letters('CELSIUS', 165, 74, 12.6, 44), c_logo(22), arc_letters('CELSIUS', 165, 199, 12.6, 44), c_logo(147), arc_letters('LIVE.FIT.GO.', 165, 303, 11.2, 44)]
for v in ('side_L', 'side_R'): save(f'{v}.cover', wc, (-240, -240, 480, 480))

decals = [{'file': 'decal_fill_k.svg', 'at': [1265, 0, 830], 'dir': [0, 0, -1], 'up': [1, 0, 0], 'size': [700, 440], 'rot': 0, 'parts': ['halo'], 'depth': 110, 'min_facing': .3}, {'file': 'decal_fill_k.svg', 'at': [945, 0, 715], 'dir': [1, 0, 0], 'size': [440, 150], 'rot': 0, 'parts': ['chassis'], 'depth': 75, 'min_facing': .4}] + [{'file': 'decal_hoop.svg', 'at': [1400, 0, 830], 'dir': 'top', 'size': [700, 700], 'rot': 0, 'parts': ['halo'], 'depth': 130, 'min_facing': .3}] + [{'file': 'decal_fill_k.svg', 'at': [1380, 255*sd, 800], 'dir': 'right' if sd > 0 else 'left', 'size': [166, 90], 'rot': 0, 'parts': ['halo'], 'depth': 45, 'min_facing': .2} for sd in (1, -1)]      # inner faces of the hoop
for n, q in TC.items():                                                        # marks on the hoop, projected along the T-camera's line of sight so that they lie as in the picture
    if 'line' in q:                                                            # thin lime line along the rear edge of the hoop's black part
        L = np.array(q['line']); r = np.abs(L).max(0) + 4; save('decal_tc_' + n, ['<path d="M' + 'L'.join('%.1f,%.1f' % tuple(v) for v in L) + f'" fill="none" stroke="{LY}" stroke-width="1.5"/>'], (*(-r), *(2*r))); decals.append({'file': f'decal_tc_{n}.svg', 'at': q['at'], 'dir': q['dir'], 'size': (2*r).round(2).tolist(), 'rot': 0, 'parts': ['halo'], 'depth': 60, 'min_facing': .04}); continue
    if 'dir' not in q: continue
    m = np.array(q['m']).reshape(3, 2); w, d = mark(q['mark']); P = np.array([(x, y, 1) for x in (-.2, w+.2) for y in (-.35, 1.35)]) @ m; r = np.abs(P).max(0) + 2
    save('decal_tc_' + n, [f'<g transform="matrix({",".join(str(v) for v in q["m"])})">{d}</g>'], (*(-r).round(2), *(2*r).round(2))); decals.append({'file': f'decal_tc_{n}.svg', 'at': q['at'], 'dir': q['dir'], 'size': (2*r).round(2).tolist(), 'rot': 0, 'parts': ['halo'], 'depth': 60, 'min_facing': .04})
b, d = mark('acura_w', '#c3c8ca'); d = f'<g transform="translate(1.35,0)">{d}</g>' + mark('acura_logo', '#c3c8ca')[1]; b += 1.35; save('decal_acura_w', [d], (0, -.05, b, 1.1)); wb = SP['cockpit']['wheel_dx']; decals.append({'file': 'decal_acura_w.svg', 'at': [XC + wb[0] - 11, 8, wb[2] + 87], 'dir': 'top', 'up': [-1, 0, 0], 'size': [146, 20], 'rot': 0, 'parts': ['wheel_badge'], 'depth': 60, 'min_facing': .1})
for sd in (1, -1):                                                             # the hoop's outer face between the wings and the black part, seen square on
    x, y, a = at(-sd*205, 30); n = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a))]); decals.append({'file': 'decal_breitling.svg', 'at': [round(x), round(y), 853], 'dir': [round(float(n[0]), 3), round(float(n[1]), 3), .1], 'size': [168, 26], 'rot': 0, 'parts': ['halo'], 'depth': 60, 'min_facing': .35})
    x, y, a = at(-sd*368, 34); n = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a))]); decals.append({'file': 'decal_cognition.svg', 'at': [round(x), round(y), 823], 'dir': [round(float(n[0]), 3), round(float(n[1]), 3), .1], 'size': [162, 29], 'rot': -7*sd, 'parts': ['halo'], 'depth': 60, 'min_facing': .35})
    dr = 'left' if sd > 0 else 'right'
    decals.append({'file': 'decal_nxe.svg', 'at': [845, 20*sd, 756], 'dir': dr, 'size': [76, 26], 'rot': 0, 'parts': ['halo'], 'depth': 60}); decals.append({'file': 'decal_aramco.svg' if sd > 0 else 'decal_valvoline.svg', 'at': [782, 20*sd, 703], 'dir': dr, 'size': [60, 17], 'rot': 0, 'parts': ['halo'], 'depth': 60})
    decals.append({'file': 'decal_cohere.svg', 'at': [1722, 292*sd, 682], 'dir': dr, 'size': [415, 69], 'rot': -1.1*sd, 'parts': ['halo', 'halo_foot_*', 'chassis'], 'depth': 70, 'min_facing': .1})      # the word runs on over the hoop's foot
    decals.append({'file': 'decal_fill_k.svg', 'at': [1206, 320*sd, 610], 'dir': dr, 'size': [200, 130], 'rot': 0, 'parts': ['body'], 'depth': 45, 'min_facing': .05}); decals.append({'file': 'decal_fill_g.svg', 'at': [1406, 318*sd, 610], 'dir': dr, 'size': [200, 130], 'rot': 0, 'parts': ['body'], 'depth': 40, 'min_facing': .05})      # the sidepod's inner edge where it meets the cell
    decals.append({'file': f'decal_pod_{"L" if sd > 0 else "R"}.svg', 'at': [1585, 460*sd, 610], 'dir': 'top', 'size': [1010, 360], 'rot': 0, 'parts': ['body'], 'depth': 110, 'min_facing': .3})
    decals.append({'file': 'decal_fill_k.svg', 'at': [1160, 158*sd, 705], 'dir': 'right' if sd > 0 else 'left', 'size': [474, 150], 'rot': 0, 'parts': ['chassis'], 'depth': 62, 'min_facing': .4})      # inner wall of the cockpit opening
    decals.append({'file': 'decal_arm.svg', 'at': [3690, 24*sd, 948], 'dir': dr, 'size': [112, 38], 'rot': 0, 'parts': ['rw_pod'], 'depth': 40})
    decals.append({'file': 'decal_e.svg', 'at': [2014, 200*sd, 725], 'dir': [0, .6*sd, .8], 'up': [0, -.8*sd, .6], 'size': [100, 72], 'rot': 0, 'parts': ['body'], 'depth': 110, 'min_facing': .5})
    decals.append({'file': 'decal_seam.svg', 'at': [1450, 236*sd, 700], 'dir': [-1, 0, .1], 'size': [6, 112], 'rot': 0, 'parts': ['chassis', 'headrest'], 'depth': 70, 'min_facing': .1}); decals.append({'file': 'decal_vword.svg', 'at': [1445, (209 if sd > 0 else 201)*sd, 688], 'dir': [-1, 0, .2], 'size': [88, 56], 'rot': 0, 'parts': ['headrest', 'chassis', 'body'], 'depth': 80})
    decals.append({'file': 'decal_zlogo.svg', 'at': [1055, 459*sd, 730], 'dir': [.62, -.7*sd, .3], 'size': [34, 21], 'rot': 0, 'parts': ['mirror_*'], 'depth': 26})      # emblem on the inner end of the mirror
for n, c in (('breitling', W), ('cognition', W), ('nxe', Y), ('aramco', W), ('valvoline', W), ('cohere', W), ('arm', W)): b, d = mark(n, c); save('decal_' + n, [d], (0, -.05, b, 1.1))
save('decal_seam', [rect(1.7, 0, 2.6, 112, '#070909')], (0, 0, 6, 112)); save('decal_zlogo', [mark('zscaler_logo')[1]], (0, -.02, 1.64, 1.04)); save('decal_fill_g', [rect(0, 0, 100, 100, G)], (0, 0, 100, 100)); save('decal_fill_k', [rect(0, 0, 100, 100, K)], (0, 0, 100, 100))
save('decal_e', [f'<ellipse cx="50" cy="36" rx="50" ry="36" fill="{W}"/><ellipse cx="50" cy="36" rx="43" ry="29" fill="none" stroke="{RED}" stroke-width="5"/>', word('E', 39, 51, 30, 22, RED, 800)], (0, 0, 100, 72))
save('decal_vword', [f'<g transform="translate(12,2) scale(32,40)">{mark("vlogo")[1]}</g>', f'<g transform="translate(2,46) scale({100/mark("valvoline")[0]},19)">{mark("valvoline")[1]}</g>'], (0, 0, 104, 66))
json.dump({'base': K, 'decals': decals, 'colors': {}, 'bias': {'halo': {'top': 1.7, 'front': .9, 'rear': 1.0}}, 'drivers': {'14': {'code': 'ALO', 'helmet_base': '#1d3fae'}, '18': {'code': 'STR', 'helmet_base': '#eceef0'}},
  'parts': {'body': {'base': K}, 'chassis': {'base': K, 'general': True}, 'fin': {'base': K}, 'airbox': {'base': K, 'views': []}, 'headrest': {'base': G, 'views': []}, 'halo': {'base': G}, 'halo_foot_*': {'base': G, 'views': []}, 'mirror_*': {'base': K}, 'stay_*': {'base': K}, 'blade_*': {'base': K, 'views': []}, 'wheel_badge': {'base': K, 'views': []}, 'fw_pylon_*': {'base': K}, 'board_*': {'base': K},
            'fw*': {'base': K}, 'rw[12]': {'base': K, 'views': ['top', 'rear']}, 'rw0': {'base': K, 'views': []}, 'rw_tip_*': {'base': K, 'views': []}, 'rw_endplate_*': {'base': K}, 'tail_stripe': {'base': Y, 'views': []}, 'rw_pod': {'base': K, 'views': []}, 'wheel_mark*': {'base': Y, 'views': []}, 'cover': {'base': K}},
  'finish': {G: [.30, .35], K: [.24, .0], W: [.34, .0], B: [.32, .1], FB: [.34, .0], Y: [.5, .0], LY: [.4, .0]}}, open(os.path.join(H, 'livery.json'), 'w'), indent=1)
