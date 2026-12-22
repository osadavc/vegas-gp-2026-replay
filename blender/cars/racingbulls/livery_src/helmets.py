"""Helmet art: drawn flat as seen from the left, right or top (mm, helmet centre at 0,0) and projected onto the shell as azimuth / elevation.
Run: uv run --with fonttools python helmets.py"""
import random
from lib import *
A, B, C = 143., 122., 133.                                                     # half length, half width, half height of the library helmet


def sph(d, view, fill, extra='', stroke=None, sw=0):
    """Project closed paths of a flat view onto (azimuth, -elevation) in degrees. Driver's left = +azimuth."""
    out = ''
    for q in segs(d):
        if math.dist(q[0], q[-1]) > .01: q = [*q, tuple(q[-1][j]+(q[0][j]-q[-1][j])/3 for j in (0, 1)), tuple(q[-1][j]+(q[0][j]-q[-1][j])*2/3 for j in (0, 1)), q[0]]   # sample the closing edge too
        pts = [q[0]]
        for i in range(1, len(q), 3):
            p0, p1, p2, p3 = q[i-1], *q[i:i+3]; n = max(2, min(40, int((math.dist(p0, p1)+math.dist(p1, p2)+math.dist(p2, p3))/2.5)))
            for k in range(1, n+1): t = k/n; u = 1-t; pts.append(tuple(u**3*p0[j]+3*u*u*t*p1[j]+3*u*t*t*p2[j]+t**3*p3[j] for j in (0, 1)))
        o = []; last = None
        for x, y in pts:
            if view in 'LR': a, c = (-x if view == 'L' else x)/A, -y/C; r = math.hypot(a, c); a, c = (a/r*.999, c/r*.999) if r > .999 else (a, c); P = (a*A, math.sqrt(1-a*a-c*c)*(B if view == 'L' else -B), c*C)
            else: a, b = y/A, x/B; r = math.hypot(a, b); a, b = (a/r*.999, b/r*.999) if r > .999 else (a, b); P = (a*A, b*B, math.sqrt(1-a*a-b*b)*C)   # from above: front at the bottom, driver's left at the right
            az = math.degrees(math.atan2(P[1], P[0])); el = math.degrees(math.asin(P[2]/math.sqrt(sum(v*v for v in P))))
            if last is not None: az += 360*round((last-az)/360)
            last = az; o.append((az, -el))
        if abs(o[-1][0]-o[0][0]) > 180:                                        # the shape goes round the pole: close it over the top
            o += [(o[-1][0], -90), (o[0][0], -90)]
        for s in (-360, 0, 360):
            if max(p[0] for p in o)+s > -185 and min(p[0] for p in o)+s < 185: out += 'M' + 'L'.join(f'{a+s:.2f} {e:.2f}' for a, e in o) + 'Z'
    st = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' if stroke else ''
    return f'<path d="{out}" fill="{fill}" fill-rule="evenodd"{st}{extra}/>'


oval = lambda cx, cy, a, b: f'M{cx-a} {cy} C{cx-a} {cy-b*.552} {cx-a*.552} {cy-b} {cx} {cy-b} C{cx+a*.552} {cy-b} {cx+a} {cy-b*.552} {cx+a} {cy} C{cx+a} {cy+b*.552} {cx+a*.552} {cy+b} {cx} {cy+b} C{cx-a*.552} {cy+b} {cx-a} {cy+b*.552} {cx-a} {cy}Z'
def around(col, a, b, cy=0): return sph(oval(0, cy, a, b), 'T', col)


def common(R, yel, red, white):
    """Side art shared by both drivers: yellow disc at the visor pivot, charging bull, big Red Bull with a white keyline."""
    v = 'R' if R else 'L'; s = 1 if R else -1; o = [sph(oval(s*36, 0, 40, 43), v, yel)]
    b = shift(shift(M['noseL_red'], 616, 437), s*-34, -17, (-1 if R else 1)*.30, .36); o += [sph(b, v, white, stroke=white, sw=2.4), sph(b, v, red)]
    t = shift(shift(M['redbullL'], -2461, 664), s*-22, 36, .33, .42); return o + [sph(t, v, white, stroke=white, sw=4), sph(t, v, red, stroke=red, sw=1)]


def filigree(col, navy, seed, n, box, wid=.9):
    r = random.Random(seed); o = ''
    for _ in range(n):
        x, y, a = r.uniform(box[0], box[2]), r.uniform(box[1], box[3]), r.uniform(3.2, 7.5); k = 1/max(.35, math.cos(math.radians(y))); m = r.random()
        if m < .55: o += ''.join(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{a*q*k:.2f}" ry="{a*q:.2f}" fill="none" stroke="{col}" stroke-width="{wid}"/>' for q in (1, .66, .32))
        elif m < .8: o += f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{a*.6*k:.2f}" ry="{a*.6:.2f}" fill="{col}"/><ellipse cx="{x+a*.18*k:.1f}" cy="{y-a*.1:.1f}" rx="{a*.32*k:.2f}" ry="{a*.32:.2f}" fill="{navy}"/>'
        else: o += f'<path d="M{x:.1f} {y:.1f} c{a*k:.1f} {-a:.1f} {a*2*k:.1f} {-a*.2:.1f} {a*1.4*k:.1f} {a*.7:.1f} c{-a*.4*k:.1f} {a*.5:.1f} {-a*k:.1f} {a*.1:.1f} {-a*1.4*k:.1f} {-a*.7:.1f}z" fill="{col}"/>'
    return o


def strip(white):                                                              # sponsor band on the top edge of the visor
    o = [f'<path d="M-86 -8.6 C-62 -13.6 -40 -15.5 0 -16 C40 -15.5 62 -13.6 86 -8.6 L90 -17 C66 -22.8 40 -25 0 -25.5 C-40 -25 -66 -22.8 -90 -17Z" fill="{white}"/>']
    for x, y, r, i in ((0, -19.6, 0, 0), (-41, -18, -4, 1), (41, -18, 4, 1), (-73, -15, -9, 2), (73, -15, 9, 2)):
        if i == 0: o.append(f'<g transform="translate({x} {y})">{cash(-15.5, -.3, 6.4, "#00d860", "#fff")}{text("Cash App", "helvm", 4.1, 4, 1.8, "#15161a", w=26)}</g>')
        elif i == 1: o.append(text('THREATLOCKER', 'black', 3, x, y+1.4, '#15161a', w=27, rot=r))
        else: o.append(f'<g transform="translate({x} {y}) rotate({r})">{text("Mobil", "avh", 4.6, -3, 2.2, "#1b2a6b", w=17)}{rect(7.5, -2.8, 4, 5.4, "#15161a")}{text("1", "futb", 3.4, 9.5, 1.6, "#fff")}</g>')
    return o


def h41():
    N, S, O, Y, R_, Wt = '#1a2670', '#b4b9c4', '#f0491f', '#f7b500', '#e8362a', '#f6f6f8'; o = [rect(-180, -90, 360, 150, N), filigree(S, N, 5, 130, (-180, -70, 180, 38)), around(S, 62, 80, -22)]
    for x, y, r in ((-46, -8, 15), (46, -6, 15), (-40, 26, 10), (42, 26, 9), (-54, -40, 9), (54, -40, 9), (-24, -88, 8), (0, -94, 9), (24, -88, 8)): o += [sph(oval(x, y, r, r), 'T', N), sph(oval(x+r*.2, y+r*.1, r*.62, r*.62), 'T', S), sph(oval(x+r*.25, y+r*.1, r*.34, r*.34), 'T', N)]
    o += [sph('M-50 20 C-60 -30 -44 -76 0 -78 C44 -76 60 -30 50 20 L47 20 C56 -30 42 -73 0 -75 C-42 -73 -56 -30 -47 20Z', 'T', O)]
    for s in (-1, 1):                                                          # orange panels from the visor over the temples to the rear, and the chin
        o += [f'<path d="M{s*30} -24 L{s*34} -44 C{s*46} -52 {s*62} -46 {s*78} -34 C{s*110} -30 {s*140} -30 {s*181} -34 L{s*181} -26 C{s*140} -20 {s*110} -20 {s*92} -14 L{s*70} -18Z" fill="{O}" stroke="#0c1030" stroke-width="1.2"/>', f'<path d="M{s*60} -58 C{s*90} -56 {s*120} -52 {s*150} -60 L{s*140} -48 C{s*115} -42 {s*90} -44 {s*64} -50Z" fill="{O}" stroke="#0c1030" stroke-width="1"/>']
        o += [text('HUGO', 'anb', 5.8, s*64, -25.4, Wt, w=27, rot=s*7), f'<g transform="translate({s*50} -41) rotate({s*14}) scale(1.16 .9)">{ford(0, -1, 20, "#1c3fa8", "#fff")}{text("RACING", "black", 3, 0, 6.4, "#1c3fa8", w=19)}</g>']
        o += [f'<path d="M0 16 L{s*60} 16 C{s*72} 14 {s*80} 12 {s*88} 18 L{s*70} 28 L{s*104} 30 L{s*96} 42 L{s*40} 40 L0 60Z" fill="{O}"/>', f'<path d="M{s*34} 27 L{s*60} 23 L{s*52} 42 L{s*30} 46Z" fill="{N}" stroke="{S}" stroke-width="1"/>', confluent(62 if s > 0 else -98, 36.5, 3.2, Wt)]
    o += common(True, Y, R_, Wt) + common(False, Y, R_, Wt)
    o += [f'<path d="M-20 -24 L-17 -56 C-8 -60 8 -60 17 -56 L20 -24Z" fill="{N}" stroke="{S}" stroke-width=".8"/>', visa(0, -52, 20, 5.4, Wt), f'<g transform="translate(0 -41) scale(.155 .125) translate(-3892 735)">{mark("rbEP", Wt)}</g>', text('Cash App', 'helvm', 2.2, 1, -29.5, Wt, w=14)]
    q = 'M-46 34 L-6 -34 L18 -42 L4 8 L14 8 L10 22 L0 24 L-6 44 L-24 44 L-18 26Z M-14 8 L-6 -14 L-12 -4 L-24 10Z M20 -40 L42 -46 L24 20 L58 18 L16 32 L10 44 L-2 46 L4 24Z'
    d = shift(q, 0, 0, .98, .98); o += [sph(d, 'T', '#0c0f24', stroke='#0c0f24', sw=5), sph(d, 'T', Wt, stroke=Wt, sw=3), sph(d, 'T', O)]
    for s in (-180, 180): o.append(f'<g transform="translate({s} -22) scale(.62 .5)"><g stroke-linejoin="round"><path d="{q}" fill="{Wt}" stroke="{Wt}" stroke-width="6"/><path d="{q}" fill="{O}"/></g></g>')
    o += [g([rect(0, 0, 30, 14, '#1c5fb4'), rect(9, 0, 4.4, 14, '#ffcf1a'), rect(0, 5, 30, 4, '#ffcf1a')], 'translate(124 26) skewX(-14) scale(1 .8)'), g([rect(0, 0, 30, 4.7, '#ff8a1f'), rect(0, 4.7, 30, 4.7, '#fff'), rect(0, 9.4, 30, 4.7, '#1d8a3c'), circ(15, 7, 2, 'none', ' stroke="#1b2f8a" stroke-width=".6"')], 'translate(-154 26) skewX(14) scale(1 .8)')]
    return o + strip(Wt)


def h30():
    P, L, K, Y, R_, Wt = '#f07fc4', '#f9c0e2', '#14182a', '#f7b500', '#e8362a', '#f8f8fa'; r = random.Random(3); o = [rect(-180, -90, 360, 150, P)]
    for _ in range(95):                                                        # koru swirls
        x, y, a, f = r.uniform(-180, 180), r.uniform(-66, 40), r.uniform(5, 10), r.choice((-1, 1)); k = 1/max(.35, math.cos(math.radians(y))); o.append(line([(x + f*a*k*(1-t/9)*math.cos(t*.95), y + a*(1-t/9)*math.sin(t*.95)) for t in range(9)], L if r.random() < .75 else '#e45fb0', 1.7))
    # crown: white oval with the silver fern and the stars of the flag, black band behind it with the number
    o += [around(K, 74, 88, -14), around(Wt, 56, 72, 2)]
    F = lambda p: sph(p, 'T', K)
    for i in range(11): t = i/10; bx, by = -26+t*40, 28-t*62; q = 25*(1-t)**.7+3; o += [F(f'M{bx} {by} C{bx-q*.5} {by-7} {bx-q} {by-8} {bx-q*1.1} {by-14} C{bx-q*.6} {by-13} {bx-q*.2} {by-9} {bx+1} {by-4}Z'), F(f'M{bx} {by} C{bx+q*.5} {by-2} {bx+q*.9} {by+2} {bx+q*1.1} {by-2} C{bx+q*.6} {by-6} {bx+q*.2} {by-7} {bx+1} {by-4}Z')]
    o += [F('M-28 32 C-10 6 6 -18 16 -38 L18 -36 C8 -14 -8 10 -25 34Z')]
    star = lambda x, y, a: 'M' + ' L'.join(f'{x+a*(1 if i%2==0 else .42)*math.sin(i*math.pi/5):.2f} {y-a*(1 if i%2==0 else .42)*math.cos(i*math.pi/5):.2f}' for i in range(10)) + 'Z'
    o += [sph(star(*p), 'T', '#d8232a') for p in ((-30, -22, 5), (20, 22, 5), (32, 2, 4.4), (4, 44, 5.4))]
    o += [sph(shift(tpath('30', 'helvi', 22, 46), 0, -76), 'T', Wt)]
    for s in (-1, 1):
        o += [f'<path d="M{s*30} -24 L{s*36} -34 C{s*60} -36 {s*80} -30 {s*100} -20 L{s*100} -12 L{s*70} -18Z" fill="{Wt}"/>', text('HUGO', 'anb', 5.8, s*62, -25.4, '#d8232a', w=25, rot=s*7), f'<g transform="translate({s*48} -42) rotate({s*14}) scale(1.28 1)">{ford(0, -1, 19, "#1c3fa8", "#fff")}{text("RACING", "black", 2.9, 0, 6.2, "#1c3fa8", w=18)}</g>']
        o += [f'<path d="M{s*74} -20 C{s*100} -34 {s*140} -32 {s*150} -20 L{s*146} 30 L{s*90} 28 L{s*62} 24 L{s*74} 14Z" fill="{K}"/>', f'<path d="M0 18 L{s*40} 18 L{s*66} 27 L{s*60} 34 L{s*30} 40 L0 44Z" fill="{Wt}"/>', f'<path d="M{s*50} 24 L{s*96} 29 L{s*92} 40 L{s*44} 38Z" fill="{K}"/>', rect(s*58-6, 29, 12, 6.4, '#d8232a', .6), text('ZURU', 'helvb', 3.4, s*58, 33.8, Wt, w=9.4)]
    o += common(True, Y, R_, Wt) + common(False, Y, R_, Wt)
    for s in (-1, 1):
        o += [rect(s*84-15, 28.4, 30, 5.4, Wt, 2.6), text('CONFLUENT', 'anm', 2.7, s*84+2, 32.4, '#15161a', w=22), ell(s*112, 34.5, 10, 4, Wt), ell(s*112, 34.5, 9, 3.2, '#d8232a'), text('BELL', 'helvb', 3.1, s*112, 36, Wt, w=11)]
    o += [f'<path d="M-22 -24 L-20 -44 C-10 -48 10 -48 20 -44 L22 -24Z" fill="{K}"/>', visa(0, -42.6, 19, 5, Wt), f'<g transform="translate(0 -33.4) scale(.135 .11) translate(-3892 735)">{mark("rbEP", Wt)}</g>', rect(-9, 24, 18, 7.6, '#d8232a', .6), text('ZURU', 'helvb', 4.2, 0, 30, Wt, w=14)]
    return o + strip(Wt)


save('helmet_41', '-180 -90 360 150', h41(), 'Arvid Lindblad, Las Vegas one-off. x = azimuth deg (+ = driver left), y = -elevation.')
save('helmet_30', '-180 -90 360 150', h30(), 'Liam Lawson, 2026 season design. x = azimuth deg (+ = driver left), y = -elevation.')
print('helmets written')
