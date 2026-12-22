"""Las Vegas 2026 helmets. svg x = azimuth in degrees (0 = middle of the visor, + = driver's left, +-180 = back), svg y = -elevation.
Shell marks are drawn in mm and scaled by 0.44 degrees per mm; anything near the crown is mapped from a flat crown disc point by point.
Sources: research/cars/cadillac/photos/helmet*, cockpit_11_driver_cam.jpg, race_11_tcam.jpg."""
import re
from marks import *
D = .44
T = lambda s, x, y, r=0: g(s, f'translate({x} {y})' + (f' rotate({r})' if r else '') + f' scale({D})')     # mark in mm, top-left at (azimuth, -elevation)
def both(s, x, y, w): return T(s, x, y) + T(s, -x-w*D, y)                                                   # same mark both sides, readable
def back(s, w, y, dx=0): return ''.join(T(s, 180*k-w*D/2+dx, y) for k in (-1, 1))                           # centred on the back, across the seam
def flat(d, n=6):
    """Flatten an absolute M/L/C/Q/H/V/Z path into polygons."""
    out, cur, p = [], [], (0, 0)
    for c, a in re.findall(r'([MLCQHVZ])([^MLCQHVZ]*)', d):
        v = [float(t) for t in re.findall(r'-?[\d.]+', a)]
        if c == 'M': cur = [(v[0], v[1])]; out.append(cur); p = cur[0]; v = v[2:]; c = 'L'
        if c in 'LHV':
            pts = [(q, p[1]) for q in v] if c == 'H' else [(p[0], q) for q in v] if c == 'V' else list(zip(v[::2], v[1::2]))
            for q in pts:
                cur += [(p[0]+(q[0]-p[0])*k/4, p[1]+(q[1]-p[1])*k/4) for k in range(1, 5)]; p = q
        if c in 'CQ':
            s = 6 if c == 'C' else 4
            for i in range(0, len(v), s):
                P = [p] + list(zip(v[i:i+s:2], v[i+1:i+s:2])); N = len(P)-1
                for k in range(1, n+1): t = k/n; cur.append(tuple(sum(math.comb(N, a)*(1-t)**(N-a)*t**a*P[a][b] for a in range(N+1)) for b in (0, 1)))
                p = P[-1]
        if c == 'Z': p = cur[0]
    return out
def crown(polys, fill, k=.62):
    """Polygons on the crown disc: centre 0,0 = top of the helmet, +y = towards the face, +x = driver's left, k degrees per mm. Text reads from the front."""
    o = ''
    for P in polys:
        q = []; last = None
        for x, y in P:
            r = math.hypot(x, y)*k; a = math.degrees(math.atan2(x, y))
            if last is not None:
                while a-last > 180: a -= 360
                while a-last < -180: a += 360
            last = a; q.append((a, r-90))
        for s in (-360, 0, 360): o += 'M' + 'L'.join(f'{a+s:.2f},{e:.2f}' for a, e in q) + 'Z'
    return f'<path d="{o}" fill="{fill}" fill-rule="evenodd"/>'
def mv(P, x, y, s, rot=0):
    c, n = math.cos(math.radians(rot)), math.sin(math.radians(rot)); return [[(x+s*(a*c-b*n), y+s*(a*n+b*c)) for a, b in p] for p in P]
def band_text(k, s, el, h, deg, fill, at, inward=False):
    """Lettering along a circle of latitude."""
    x0, y0, x1, y1 = bounds(k, s, .03); return ''.join(g(text(k, s, deg, h, fill, .03), f'translate({at-deg/2+o:.1f} {-el-h/2:.1f})') for o in (-360, 0, 360))
def pixels(e0, e1, col, seed, n, s=5.2, fade=True):
    R = random.Random(seed); o = ''
    for _ in range(n):
        e = e0+(e1-e0)*(R.random()**1.5 if fade else R.random()); a = R.uniform(-180, 180); c = max(.15, math.cos(math.radians(e))); w, h = s*R.choice([.5, .8, 1, 1.6])/c, s*R.choice([.5, .8, 1, 1.7]); o += f'<rect x="{a:.1f}" y="{-e:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{col}"/>'
    return o
VIS = 'M-66 -15Q-60 -22 0 -23Q60 -22 66 -15Q70 0 60 12Q30 22 0 23Q-30 22 -60 12Q-70 0 -66 -15Z'
BOX = (-180, -90, 360, 150)
def card(x, y, r): return T('<rect width="44" height="62" rx="5" fill="#1a2fa8" stroke="#4c6bff" stroke-width="1.5"/>' + text('avd', 'A', 7, 9, '#e8ecff', x=4, y=4) + '<path d="M22 42C8 30 14 20 22 28C30 20 36 30 22 42Z" fill="#ffd3e6"/>', x, y, r)
def chip(x, y, r=6.5): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="#2338b8"/><circle cx="{x}" cy="{y}" r="{r*.84:.1f}" fill="none" stroke="#dfe6ff" stroke-width="{r*.26:.1f}" stroke-dasharray="{r*.44:.1f} {r*.44:.1f}"/><circle cx="{x}" cy="{y}" r="{r*.5:.1f}" fill="none" stroke="#dfe6ff" stroke-width=".6"/>'
def perez(save):
    ink, w = '#07070a', '#f4f5f8'
    d = '<linearGradient id="ir" gradientUnits="userSpaceOnUse" x1="-180" x2="180" y1="0" y2="0">' + ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in ((0,'#38c6e6'),(.1,'#5a4be0'),(.22,'#c07be8'),(.34,'#38d0dc'),(.5,'#4a63ea'),(.66,'#38d0dc'),(.78,'#c07be8'),(.9,'#5a4be0'),(1,'#38c6e6'))) + '</linearGradient><linearGradient id="lv" x1="0" x2="1"><stop offset="0" stop-color="#a99cf4"/><stop offset=".45" stop-color="#58d2ee"/><stop offset="1" stop-color="#7be8e4"/></linearGradient>'
    b = f'<rect x="-180" y="-90" width="360" height="150" fill="{ink}"/>'
    for s in (1, -1):
        L = lambda p, k=1.25: line([(s*x, y) for x, y in p], 'url(#ir)', k)
        for p in ([(36, -36), (48, -47), (70, -49.5), (104, -53.6), (147, -56.4), (180, -55.6)], [(44, -26), (58, -34), (90, -32.4), (125, -37.6), (154, -40.8), (180, -41.3)], [(47, -22.6), (61, -30), (90, -28), (125, -33), (154, -36.2), (180, -36.7)]): b += L(p)
        for p in ([(90, -13), (116, -13), (133, -19), (180, -21.5)], [(90, -9), (116, -9), (133, -14.5), (180, -17)], [(90, -5), (116, -5), (133, -4), (180, -2)]): b += L(p)
        b += L([(27, 32), (66, 32), (80, 17), (127, 17), (135, 27), (180, 27)]) + L([(0, 37), (48, 37), (62, 32)]) + L([(53, 52), (70, 33), (132, 33), (145, 41)]) + L([(133, 17), (142, -6)])
        b += poly([(s*x, y) for x, y in ((74, 24.5), (82, 17.5), (126, 17.5), (124, 24.5))], '#8f7be6', 'opacity=".9"') + poly([(s*x, y) for x, y in ((74, 24.5), (82, 17.5), (101, 17.5), (99, 24.5))], '#5fd0ee', 'opacity=".85"')
        b += (card(147, 5, 8) + card(139, 11, -10)) if s > 0 else (card(-167, 5, -8) + card(-159, 10, 10)); b += chip(s*136, 34) + chip(s*145, 38, 5)
    b += both(tommy(46, 26), 53, -28, 46) + both(jimbeam(34, 28, w, True, ink), 76, -26, 34) + both(f'<g stroke="{w}" stroke-width="1.1">' + cadillac(164, 17, w) + '</g>', 33, -45, 164) + both(frontieras(66, 9, w, ink), 66, 46, 66) + both(twgai(66, 21, w), 128, 1, 66)
    b += T(telcel(50, 15, w), 117, 18.5) + T(text('avd', 'infinitum', 56, 12, w), -142, 19)
    b += both('<ellipse cx="14" cy="9" rx="13" ry="8.5" fill="#f6c21a" stroke="#fff" stroke-width="1.5"/>' + text('avd', 'mercado', 34, 8, w, x=31, y=0) + text('avd', 'libre', 20, 8, w, x=31, y=9), 86, 35, 66)
    b += both('<ellipse cx="19" cy="13" rx="19" ry="13" fill="#fff"/><ellipse cx="19" cy="13" rx="17" ry="11.4" fill="#d0142c"/>' + text('avb', 'KitKat', 28, 10, '#fff', shear=.15, x=5, y=8), 112, 44, 38)
    b += T(crest(86, 34, w), -18.9, -53) + T(cadillac(150, 15, w), -33, -36.5) + T(text('avr', 'FORMULA 1 TEAM', 130, 8, w, .16), -28.6, -28)
    b += f'<path d="{VIS}" fill="#1c1a10" stroke="#23262c" stroke-width="1.2"/>' + T(text('sign', 'Las Vegas', 124, 32, 'url(#lv)'), -27, 43)
    b += back(text('avr', 'SERGIO', 46, 11, w, .04) + text('avb', 'PEREZ', 52, 11, w, .04, x=49), 101, -31.4) + back(text('avb', 'SCHUBERTH', 60, 9, w, .04), 60, -13) + back(twggm(92, 26, w, ink), 92, 4) + back(text('avd', 'NEVER GIVE UP', 66, 6, w, .08), 66, 27) + back(text('avb', 'Luuna', 70, 18, w), 70, 32)
    for x, y in ((180, -46.5), (-180, -46.5), (153, -43.8), (-153, -43.8), (180, -7), (-180, -7), (155, -8), (-155, -8)): b += f'<ellipse cx="{x}" cy="{y}" rx="2.3" ry="1.9" fill="#4a4f57" stroke="#8d929a" stroke-width=".5"/>'
    # crown, from the rear helmet photo and the T-camera: lens-shaped flag just behind the top (green on the driver's left), iridescent line round the crown, pixels in front, TWG AI mark
    front = lambda x: -9.5 + 29.5*(abs(x)/58)**2.2; rear = lambda x: -45.5 + 39.5*(abs(x)/57)**2.6; front = lambda x: -9.5 + 27*(abs(x)/53)**2.2; rear = lambda x: -41.5 + 36.5*(abs(x)/53)**2.6; lens = lambda x0, x1, g0=0, g1=0: [(x, front(x)+g0) for x in range(x0, x1+1, 2)] + [(x, rear(x)+g1) for x in range(x1, x0-1, -2)]
    ringp = lambda r: [((r(t))*math.sin(math.radians(t)), r(t)*math.cos(math.radians(t))) for t in range(0, 361, 6)]; rr = lambda t: 53 + 8.5*abs(math.sin(math.radians(t)))**2 - 5.5*max(0, -math.cos(math.radians(t)))
    c = crown([[(x*1.012, y*1.012) for x, y in ringp(rr)]], '#5a6cf0') + crown([[(x*.985, y*.985) for x, y in ringp(rr)]], ink); R = random.Random(4); px = []
    for _ in range(520):
        x, y = R.uniform(-56, 56), R.uniform(-4, 52); r = math.hypot(x, y); lim = rr(math.degrees(math.atan2(x, y)))*.95
        if r > lim-3 or y < front(x)+4 or r < lim*.6 or R.random() > (r/lim)**1.6: continue
        w_, h_, sk = R.choice([3, 4, 5.5, 7]), R.choice([3, 4, 5.5]), .35*(1 if x > 0 else -1); px.append([(x, y), (x+w_, y), (x+w_+sk*h_, y+h_), (x+sk*h_, y+h_)])
    c += crown(px, w) + crown([lens(24, 53)], '#0c7a4e') + crown([lens(-24, 24)], '#f6f6f4') + crown([lens(-53, -24)], '#cf1f2e') + crown([[(x, front(x)+1.6) for x in range(-53, 54, 2)] + [(x, front(x)) for x in range(53, -54, -2)]], '#c8102e')
    arc = lambda r0, r1, a0, a1: [(r0*math.sin(math.radians(t)), -27.5+r0*math.cos(math.radians(t))) for t in range(a0, a1+1, 6)] + [(r1*math.sin(math.radians(t)), -27.5+r1*math.cos(math.radians(t))) for t in range(a1, a0-1, -6)]     # emblem: upright seen from behind
    E = lambda p, col, k=1.15: crown([[(x*k, -27.5 + y*k) for x, y in p]], col)          # coat of arms, upright from behind: ring of lettering, wreath, eagle on a cactus with a snake
    for t in range(-84, 265, 12):
        a0, a1 = math.radians(t), math.radians(t+7); c += E([(9.6*math.sin(a0), 9.6*math.cos(a0)), (9.6*math.sin(a1), 9.6*math.cos(a1)), (8.6*math.sin(a1), 8.6*math.cos(a1)), (8.6*math.sin(a0), 8.6*math.cos(a0))], '#6d6a60')
    c += crown([arc(8.4, 6.7, 112, 248)], '#3f7f46') + E([(-4.4, -4.4), (4.4, -4.4), (3, -5.8), (-3, -5.8)], '#8fb9c4') + E([(-2.6, -2.6), (-.6, -2), (.8, -2.6), (3, -2.2), (2.2, -4.4), (-2, -4.4)], '#3f7d3a')
    c += E([(-.6, -2.2), (-3.2, -.6), (-5.6, 2.6), (-6, 5.4), (-4.2, 4.4), (-3.8, 6.4), (-2.2, 5), (-1.4, 6.6), (-.2, 4.6), (1, 5.6), (2.4, 6), (3.6, 5), (3.2, 3.8), (2, 2.6), (2.4, .2), (3.8, -1.4), (1.4, -1.8)], '#5d3a1e') + E([(-4.8, 3.2), (-2.6, 1), (-1.2, 2.4), (-2, 4.4), (-3.4, 3.4)], '#9a6630') + E([(-.8, 0), (.8, 1.6), (.6, -1), (-.4, -1.6)], '#8a5a2c') + E([(3.4, 5.2), (5, 4.2), (3.4, 4)], '#e2a93a') + E([(3.4, 3.9), (5.2, 2.6), (4.2, 1), (5.4, -.6), (4.6, -.8), (3.4, 1), (4.4, 2.4), (3, 3.4)], '#4f9a4a')
    q = flat(AI_P); xs, ys = [p[0] for P in q for p in P], [p[1] for P in q for p in P]; k_ = 25/(max(xs)-min(xs)); c += crown([[((min(xs)+max(xs))/2*k_ - x*k_, 14 + (y-(min(ys)+max(ys))/2)*k_) for x, y in P] for P in q], w)
    q = flat(TWG_P); xs, ys = [p[0] for P in q for p in P], [p[1] for P in q for p in P]; k_ = 30/(max(xs)-min(xs)); c += crown([[((min(xs)+max(xs))/2*k_ - x*k_, 29 + (y-(min(ys)+max(ys))/2)*k_) for x, y in P] for P in q], w)
    save('helmet_11.svg', BOX, G('shell', b) + G('crown', c), 'Sergio Perez, Las Vegas 2026 (Schuberth). Gloss black, iridescent pinstripes, smoked gold visor.', d)
def sticker(x, y, w, h, cols, label, seed, r=0):
    R = random.Random(seed); pts = [(w/2+w/2*math.cos(a)*R.uniform(.86, 1.04), h/2+h/2*math.sin(a)*R.uniform(.86, 1.04)) for a in [i*math.pi/9 for i in range(18)]]; c = f'st{seed}_{int(x*7)}'.replace('-', 'n')
    o = poly(pts, '#ffffff', 'stroke="#ffffff" stroke-width="4" stroke-linejoin="round"') + f'<clipPath id="{c}"><polygon points="' + ' '.join('%.1f,%.1f' % p for p in pts) + f'"/></clipPath><g clip-path="url(#{c})"><rect width="{w}" height="{h}" fill="{cols[0]}"/><rect y="{h*.34:.1f}" width="{w}" height="{h*.3:.1f}" fill="{cols[1]}"/><rect y="{h*.6:.1f}" width="{w}" height="{h*.4:.1f}" fill="{cols[2]}"/><circle cx="{w*.7:.1f}" cy="{h*.26:.1f}" r="{h*.12:.1f}" fill="#ffd34a"/>'
    for i in range(9): bx = R.uniform(0, w*.9); bh = h*R.uniform(.1, .34); o += f'<rect x="{bx:.1f}" y="{h*.62-bh:.1f}" width="{w*R.uniform(.06, .16):.1f}" height="{bh:.1f}" fill="{R.choice(cols[3:])}"/>'
    return T(o + '</g>' + text('avb', label, w*.8, h*.14, '#ffffff', x=w*.1, y=h*.68, extra='stroke="#3a1c10" stroke-width=".9"'), x, y, r)
def shield(w, h):
    p = f'M{w*.12} {h*.08}Q{w*.3} {h*.16} {w*.5} 0Q{w*.7} {h*.16} {w*.88} {h*.08}L{w} {h*.26}Q{w*.86} {h*.44} {w*.97} {h*.62}Q{w} {h*.86} {w*.5} {h}Q0 {h*.86} {w*.03} {h*.62}Q{w*.14} {h*.44} 0 {h*.26}Z'
    return f'<path d="{p}" fill="#f6f6f4" stroke="#14161a" stroke-width="5"/><path d="M{w*.14} {h*.1}Q{w*.3} {h*.18} {w*.5} {h*.03}Q{w*.7} {h*.18} {w*.86} {h*.1}L{w*.97} {h*.27}L{w*.93} {h*.33}H{w*.07}L{w*.03} {h*.27}Z" fill="#e04a26"/>' + text('dinc', 'US', w*.26, h*.15, '#14161a', x=w*.37, y=h*.14) + text('dinc', '77', w*.56, h*.44, '#14161a', x=w*.22, y=h*.41)
def bottas(save):
    si, ink = '#dfe1e4', '#17181a'
    d = '<linearGradient id="br" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#d3d6d9"/><stop offset=".45" stop-color="#eceef0"/><stop offset=".75" stop-color="#dcdee1"/><stop offset="1" stop-color="#b4b7bb"/></linearGradient><linearGradient id="mv" x1="0" x2="1"><stop offset="0" stop-color="#8f949b"/><stop offset=".3" stop-color="#f4f6f8"/><stop offset=".5" stop-color="#4a4e55"/><stop offset=".7" stop-color="#f4f6f8"/><stop offset="1" stop-color="#8f949b"/></linearGradient>'
    b = '<rect x="-180" y="-90" width="360" height="150" fill="url(#br)"/>'; R = random.Random(9); b += ''.join(f'<rect x="-180" y="{R.uniform(-60, 60):.1f}" width="360" height=".22" fill="{R.choice(["#ffffff", "#8d9197"])}" opacity=".35"/>' for _ in range(110))
    seam = lambda p: line(p, '#7d8187', .7) + line([(x+.7, y+.7) for x, y in p], '#ffffff', .5, 'opacity=".7"'); riv = lambda x, y: f'<circle cx="{x}" cy="{y}" r="1.8" fill="#aeb2b7" stroke="#74787e" stroke-width=".45"/>'
    S = [['#f7a13c','#d9542b','#3d7f86','#8c3a1e','#e8c27a','#2d4f7a'], ['#5b9fd6','#e2783a','#a8402a','#f0c46a','#2f6a4c','#7a2c5a'], ['#7a3f8c','#f08a3c','#c8362c','#f4d06a','#2c5f9e','#3a2140']]
    for s in (1, -1):
        for p in ([(44, -57), (46, -28), (52, -25)], [(52, -36), (88, -27), (132, -30), (180, -27)], [(106, -23), (158, -23), (161, 18), (108, 18), (106, -23)], [(66, 31), (104, 27), (108, 52), (62, 55)]): b += seam([(s*x, y) for x, y in p])
        for x, y in ((49, -30), (56, -34), (154, -20), (111, -20), (70, 35), (101, 31)): b += riv(s*x, y)
    b += both(cadillac(120, 14, ink), 74, -40, 120) + both(jimbeam(30, 26, ink, True, '#ffffff'), 61, -25, 30) + both(twgai(56, 18, ink), 117, -19, 56) + both(text('avb', 'infinitum', 62, 11, ink), 115, -6, 62) + both(text('snell', 'The Vineyard', 60, 12, '#4a4d52') + text('snell', 'Retreat', 38, 11, '#4a4d52', x=12, y=14), 115, 3.5, 60) + both(frontieras(76, 11, ink, si), 68, 40, 76)
    for s in (1, -1): b += sticker(43 if s > 0 else -66, 26, 52, 52, S[0], 'MOJAVE', 20+s) + sticker(108 if s > 0 else -128, 29, 46, 56, S[1], 'OATMAN', 24+s) + sticker(128 if s > 0 else -148, 20, 46, 58, S[0], 'PETRIFIED FOREST', 28+s)
    b += T('<circle cx="22" cy="22" r="22" fill="#e9eaec" stroke="#5d6166" stroke-width="2"/><circle cx="22" cy="22" r="15" fill="none" stroke="#5d6166" stroke-width="1.4"/>' + text('dinc', '66', 15, 13, '#5d6166', x=14.5, y=15), -100, 20) + T(crest(96, 38, ink), -21, -55) + sticker(26, -56, 44, 58, S[1], 'HEART OF ROUTE 66', 41) + T('<rect width="46" height="28" rx="3" fill="#fff" stroke="#3f8fd0" stroke-width="2"/>' + text('avb', 'CALIFORNIA', 38, 8, '#e2542c', x=4, y=6) + '<circle cx="23" cy="20" r="5" fill="#f6a23c"/>', -62, -55, 24)
    b += '<path d="M-76 -29Q0 -36 76 -29L73 -15Q0 -23 -73 -15Z" fill="#ffffff"/>' + T(cadillac(120, 13, ink), -26.4, -33) + T(text('avr', 'FORMULA 1 TEAM', 110, 7, ink, .16), -24, -25.5) + T(tommy(42, 23), -50, -31) + T(tommy(42, 23), 31.5, -31)
    b += '<path d="M-67 -15Q0 -23 67 -15Q70 0 60 12Q30 22 0 23Q-30 22 -60 12Q-70 0 -67 -15Z" fill="url(#mv)" stroke="#5d6166" stroke-width=".9"/>' + sticker(-13.6, 33, 62, 54, S[2], 'AMARILLO TEXAS', 50)
    b += back(twggm(84, 22, '#8b8f94', si), 84, -21) + back(text('avb', 'Stilo', 46, 14, '#2a2c30'), 46, 19)
    for k in (-1, 1): b += sticker(180*k-13, -4, 60, 44, S[2], 'ROUTE 66', 60) + sticker(180*k-24, 31, 62, 52, S[0], 'NEW MEXICO', 64) + sticker(180*k+9, 25, 46, 60, S[1], 'ARIZONA', 68) + sticker(180*k-34, 9, 44, 70, S[2], 'MISSOURI', 72)
    c = pixels(63.5, 72, ink, 8, 58, 4.2, False) + ''.join(f'<rect x="-180" y="{y}" width="360" height="{h}" fill="{f}"/>' for y, h, f in ((-62.5, 6.4, '#e6e8ea'), (-56.4, .6, '#8a8e94'), (-62.8, .5, '#8a8e94')))
    c += band_text('dinc', '100 YEARS OF ROUTE 66', 59.3, 4.6, 96, ink, 84) + band_text('dinc', '1926 - 2026', 59.3, 4.6, 46, ink, -100) + back(shield(54, 60), 54, -55)
    c += crown(mv(flat(AI_P), -83.5, -9, .058, -13.2), ink) + crown(mv(flat(TWG_P), -36, 9, .052, -13.2), ink)
    save('helmet_77.svg', BOX, G('shell', b) + G('crown', c), 'Valtteri Bottas, Las Vegas 2026 (Stilo, Route 66 centenary). Brushed silver, mirrored visor. Travel stickers are simplified stand-ins at the right place, size and colour.', d)
def G(i, s): return f'<g id="{i}">{s}</g>'
def build(save): perez(save); bottas(save)
