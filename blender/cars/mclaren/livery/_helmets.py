"""Las Vegas 2026 helmets of Norris and Piastri -> helmet_1.png, helmet_81.png (azimuth -180..180, elevation 60..-90, same frame as the library's helmet svg).
Sides are drawn flat in degrees; the crown is drawn as seen from the T-camera and wrapped over the pole. From lv_helmet_1_side, lv_helmets_front, lv_helmets_rear,
lv_helmet_81, lv_helmet_81_close and the T-cam video stills. Run after _draw.py with the same command."""
import io, json, math, os, random, subprocess, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _draw as D
from _draw import T_, G, poly, rect, circ, smooth, star, mc, okx, digit, W
HERE = D.HERE; ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..')); PX = 8                                                      # pixels per degree
GOLD, DGOLD = '#c79a3e', '#7d5f28'


def raster(svg, w, h):
    js = "const s=require(process.argv[1]+'/node_modules/sharp');let b=[];process.stdin.on('data',d=>b.push(d)).on('end',async()=>process.stdout.write(await s(Buffer.concat(b),{unlimited:true}).resize(+process.argv[2],+process.argv[3],{fit:'fill'}).png().toBuffer()))"
    return np.asarray(Image.open(io.BytesIO(subprocess.run(['node', '-e', js, ROOT, str(w), str(h)], input=svg.encode(), capture_output=True, check=True).stdout)).convert('RGBA')).astype('f4')/255


def compose(n, side, crown, R=62):
    """side: svg body in degrees (x azimuth, y -elevation). crown: svg body in degrees from the pole, seen from behind, forward up."""
    S = raster(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="-180 -90 360 150">{side}</svg>', 360*PX, 150*PX)
    C = raster(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="{-R} {-R} {2*R} {2*R}">{crown}</svg>', 2*R*PX, 2*R*PX)
    H, Wd = S.shape[:2]; az = np.radians((np.arange(Wd)+.5)/PX-180)[None]; r = ((np.arange(H)+.5)/PX)[:, None]; u, v = -r*np.sin(az), r*np.cos(az)
    x, y = (u+R)*PX-.5, (R-v)*PX-.5; ok = (r < R)*np.ones_like(az) > 0; i, j = np.clip(y, 0, C.shape[0]-2).astype(int), np.clip(x, 0, C.shape[1]-2).astype(int); f, g = np.clip(y-i, 0, 1)[..., None], np.clip(x-j, 0, 1)[..., None]
    c = (C[i, j]*(1-g)+C[i, j+1]*g)*(1-f)+(C[i+1, j]*(1-g)+C[i+1, j+1]*g)*f; a = c[..., 3:]*ok[..., None]; o = S[..., :3]*(1-a)+c[..., :3]*a
    Image.fromarray((np.clip(o, 0, 1)*255).astype('u1')).save(os.path.join(HERE, f'helmet_{n}.png'), optimize=True)


def curl(x, y, r, a, d, w, c):
    """One acanthus scroll: a tightening spiral with leaves."""
    p = []; out = []
    for i in range(34):
        t = i/33; q = a+d*t*8.6; k = r*(1-t)**.85; p.append((x+k*math.cos(q), y+k*math.sin(q)))
    out.append(f'<path d="M{" L".join(f"{u:.2f},{v:.2f}" for u, v in p)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>')
    for i in (1, 5, 9, 14):
        q = a+d*i/33*8.6; k = r*(1-i/33)**.85; X, Y = x+k*math.cos(q), y+k*math.sin(q); l = r*.42; e = q+d*.55
        out.append(f'<path d="M{X:.2f},{Y:.2f} Q{X+l*.8*math.cos(e-.5):.2f},{Y+l*.8*math.sin(e-.5):.2f} {X+l*math.cos(e):.2f},{Y+l*math.sin(e):.2f} Q{X+l*.5*math.cos(e+.7):.2f},{Y+l*.5*math.sin(e+.7):.2f} {X:.2f},{Y:.2f}Z" fill="{c}"/>')
    return ''.join(out)


def filigree(x0, y0, x1, y1, seed, step=9.5, w=.42, keep=lambda x, y: True):
    R = random.Random(seed); o = []; y = y0; row = 0
    while y < y1:
        x = x0+(row % 2)*step/2
        while x < x1:
            X, Y = x+R.uniform(-1.2, 1.2), y+R.uniform(-1.2, 1.2)
            if keep(X, Y): o.append(curl(X, Y, step*R.uniform(.46, .62), R.uniform(0, 6.3), R.choice((-1, 1)), w, GOLD if R.random() < .8 else DGOLD))
            x += step
        y += step*.88; row += 1
    return ''.join(o)


def band(pts, w=2.2, closed=False):
    """Gold double line with a row of beads between."""
    q = smooth(pts, closed); d = 'M'+' L'.join(f'{x:.2f},{y:.2f}' for x, y in q)+('Z' if closed else '')
    return f'<path d="{d}" fill="none" stroke="{GOLD}" stroke-width="{w}"/><path d="{d}" fill="none" stroke="#0c0c0d" stroke-width="{w*.66}"/><path d="{d}" fill="none" stroke="{GOLD}" stroke-width="{w*.34}" stroke-dasharray=".5 .55"/>'


def claw(x, y, h, rot=0, c='#6ed216'):
    """Monster M: three torn strokes."""
    s = h/100; a = 'M{0},-50 L{1},-46 L{2},-10 L{3},20 L{4},50 L{5},18 L{6},-8 L{7},-34Z'
    return G(f'translate({x} {y}) rotate({rot}) scale({s})', *[G(f'translate({dx} {dy})', f'<path fill="{c}" d="M-11,-50 L7,-44 L4,-20 L9,2 L4,22 L6,34 L-2,{e} L-6,20 L-3,4 L-8,-16 L-5,-34Z"/>') for dx, dy, e in ((-30, 4, 44), (0, 0, 56), (30, 4, 44))])


def monster(x, y, w, rot, skew=0): return G(f'translate({x} {y}) rotate({rot}) skewX({skew})', T_('MONSTER', 'copper', 0, -2.4, w, w*.15, W), T_('ENERGY', 'avenirD', 1, 4.6, w*.72, w*.065, '#6ed216', track=.5))
def android(x, y, w): return T_('Android', 'avenirD', x, y, w, w*.24, W) + f'<path d="M{x-5},{y+9.5} A5,5 0 0 1 {x+5},{y+9.5}Z" fill="{W}"/>' + circ(x-2, y+7.6, .5, '#222') + circ(x+2, y+7.6, .5, '#222') + f'<path d="M{x-3},{y+5.6} l-1.4,-2 M{x+3},{y+5.6} l1.4,-2" stroke="{W}" stroke-width=".7"/>'
def droplogo(x, y, s, c): return ''.join(poly([(x+a*s, y+b*s), (x+(a+1)*s, y+(b-.62)*s), (x+(a+2)*s, y+b*s), (x+(a+1)*s, y+(b+.62)*s)], c) for a, b in ((-2, -.65), (0, -.65), (-2, .62), (0, .62)))


def strip(y=-10.5, h=7):
    """Sun strip on the visor: teal allwyn between black ends with Mastercard and Dropbox. Same on both helmets."""
    o = [rect(-78, y-h/2, 78, y+h/2, '#131417'), rect(-30, y-h/2, 30, y+h/2, D.T), circ(-10.5, y, 2.5, '#35b6d8'), circ(-10.5, y, 1.1, D.T), T_('allwyn', 'round', 3, y+.3, 19, 4.8, W)]
    for s in (-1, 1): o += [mc(s*40, y, 2.2), rect(s*63-8.5, y-h/2, s*63+8.5, y+h/2, W), droplogo(s*63-4.6, y, .75, '#1559e0'), T_('Dropbox', 'helM', s*63+2, y+.2, 9.4, 2.6, '#16181c')]
    return ''.join(o)


def visor(): return poly(smooth([(-84, -14), (-40, -16), (0, -16), (40, -16), (84, -14), (86, 4), (60, 17), (0, 23), (-60, 17), (-86, 4)], True), '#0b0c0e')


def norris():
    s = [rect(-180, -90, 180, 60, '#0c0c0d')]
    for d in (-1, 1):
        cx = d*100; s.append(filigree(cx-62 if d < 0 else cx-46, -34, cx+46 if d < 0 else cx+62, 44, 7+d, keep=lambda x, y: (x+100*-d*-1 if False else True) and ((x-d*97)**2+(y+9)**2 > 19**2) and abs(x) > 52+max(0, -y)*.1 and (y > 18 or abs(x) > 88 or y < -20)))
        s.append(filigree(min(d*22, d*78), 27, max(d*22, d*78), 47, 21+d, 7.6, .36))
        s.append(band([(d*168, -36), (d*130, -37), (d*96, -33), (d*72, -26), (d*68, -12), (d*88, -8), (d*93, 4), (d*84, 14), (d*62, 24), (d*30, 31), (0, 33)])); s.append(band([(d*170, 44), (d*110, 47), (d*50, 50), (0, 52)], 1.8)); s.append(band([(d*169, -36), (d*171, 0), (d*170, 44)], 1.8))
        # LN medallion with ribbon
        s += [circ(cx, -10, 17.5, '#0c0c0d', stroke=GOLD, stroke_width=.6), circ(cx, -10, 14.6, 'none', stroke='#8f949b', stroke_width=.35)] + [curl(cx+12*math.cos(a), -10+12*math.sin(a), 3.1, a, 1, .32, GOLD) for a in np.arange(12)*math.pi/6]
        s += [T_('L', 'bodoni', cx-3, -11.5, 6, 12, '#b9bec6'), T_('N', 'bodoni', cx+2.6, -8.5, 8.5, 12, '#b9bec6'), poly([(cx-24, 5), (cx-6, 12), (cx-8, 17), (cx-26, 10)], '#1a1a1d', stroke=GOLD, stroke_width=.35), poly([(cx+24, 5), (cx+6, 12), (cx+8, 17), (cx+26, 10)], '#1a1a1d', stroke=GOLD, stroke_width=.35), T_('LANDO', 'copper', cx-16, 11, 13, 2.8, GOLD, 21), T_('NORRIS', 'copper', cx+16, 11, 13, 2.8, GOLD, -21)]
        s += [poly([(cx, -31), (cx-8, -24), (cx+8, -24)], '#0c0c0d', stroke=GOLD, stroke_width=.4), star(cx, -26.5, 1.8, top=GOLD, left=GOLD, bottom=GOLD, right=GOLD), T_('SINCE MCMXCIX', 'copper', d*106, 31, 26, 3, GOLD, 4*d)]
        s += [claw(d*54, -31, 19, 0), monster(d*78, -42.5, 62, 7*d, -6*d), T_('ETIHAD', 'optima', d*46, 24.5, 13, 3, W, -18*d)]
    s += [visor(), strip(), okx(0, -24, 24, 7.4), android(0, 43, 19), T_('1', 'bodoni', 0, 36, 2.4, 5.6, GOLD), T_('RACE AGAINST DEMENTIA', 'avenirB', 16, 33, 13, 1.6, W), T_('LNKART', 'avenirB', -40, 38, 8, 2.2, W), rect(-13, -44, 13, -33, '#1b1b1e', 2), T_('PURE', 'avenirD', 0, -40.3, 15, 3.8, W), T_('ELECTRIC', 'avenir', 0, -35.8, 15, 1.9, '#9ba0a6'), f'<ellipse cx="180" cy="-26" rx="8" ry="4.4" fill="{W}"/><ellipse cx="-180" cy="-26" rx="8" ry="4.4" fill="{W}"/>']
    # crown: a spade with the oval of the 1 on top, L and N in its lobes, gold leaf all round (T-camera frames at 273.1 and 319.1 s)
    SV = '#c3c8d0'; BK = '#0d0d0f'; dbl = lambda d, w=2., f=BK: f'<path d="{d}" fill="{f}" stroke="{SV}" stroke-width="{w}" stroke-linejoin="round"/><path d="{d}" fill="{f}" stroke="{BK}" stroke-width="{w*.56}" stroke-linejoin="round"/>'
    sp = lambda k, y=0: f'M0,{-9*k+y} C{3*k},{0*k+y} {21*k},{6*k+y} {21*k},{19*k+y} C{21*k},{29*k+y} {11*k},{33*k+y} {2*k},{28*k+y} L{-2*k},{28*k+y} C{-11*k},{33*k+y} {-21*k},{29*k+y} {-21*k},{19*k+y} C{-21*k},{6*k+y} {-3*k},{0*k+y} 0,{-9*k+y}Z'
    out = lambda x, y: x*x+y*y < 41**2 and not (abs(x) < np.interp(y, [-22, -8, 6, 14, 30, 36, 42], [2, 7, 21, 26, 26, 17, 15]) and y > -20)
    c = [filigree(-44, -44, 44, 44, 5, 7.4, .72, keep=out), filigree(-41, -41, 44, 44, 9, 6.1, .34, keep=out)]
    c += [f'<path d="M-15,45 C-22,38 -28,30 -27.5,19 C-27,6 -6,0 0,-19 C6,0 27,6 27.5,19 C28,30 22,38 15,45" fill="none" stroke="{GOLD}" stroke-width=".55"/>', dbl('M-1.8,27 C-2.4,35 -6,41 -12,45 L12,45 C6,41 2.4,35 1.8,27Z', 1.7), f'<path d="M0,32 C-.6,37 -3,41 -6,43.4 L6,43.4 C3,41 .6,37 0,32Z" fill="none" stroke="{SV}" stroke-width=".45"/>', dbl(sp(1.)), f'<path d="{sp(.86, 2.4)}" fill="none" stroke="{SV}" stroke-width=".45"/>']
    c += [filigree(d*13-6, 13, d*13+6, 30, 31+d, 4.6, .3, keep=lambda x, y: (abs(x)-12.6)**2/46+(y-20)**2/64 < 1) for d in (-1, 1)]
    c += [T_(t, 'copper', d*13.8, 20.4, w, 10, '#a9afb9', -d*6) for d, t, w in ((-1, 'L', 6.4), (1, 'N', 8))]
    e = lambda a, b, w, q: f'<ellipse cx="0" cy="13.6" rx="{a}" ry="{b}" fill="{BK}" stroke="{q}" stroke-width="{w}"/>'; one = 'M-4.6,2.6 L1.9,2.6 L2.2,19.4 L4.4,19.4 L4.4,23.4 L-3.6,23.4 L-3.6,19.4 L-1.8,19.4 L-2,7 L-4.6,7Z'
    c += [e(10.2, 14.8, .6, SV), e(9.2, 13.8, .4, SV), f'<path d="{one}" fill="{SV}" stroke="{SV}" stroke-width="3"/><path d="{one}" fill="{BK}" stroke="{BK}" stroke-width="2.1"/><path d="{one}" fill="#dcb44c"/><path d="M-.1,3.2 L.2,22.8" stroke="#7d5c1c" stroke-width=".5"/>']
    c += [f'<path d="M{d*6.9-.6},{y} h1.2 M{d*6.9},{y-.6} v1.2" stroke="{SV}" stroke-width=".35"/>' for d in (-1, 1) for y in (8, 11, 14, 17)]
    for d in (-1, 1): c.append(band([(d*30, 46), (d*36, 26), (d*38, 6), (d*34, -20), (d*24, -40)], 1.6))
    compose(1, ''.join(s), ''.join(c), 52)


def piastri():
    g = '<defs><linearGradient id="hg" x1="0" x2="1"><stop offset="0" stop-color="#4a4e57"/><stop offset=".25" stop-color="#2b2d33"/><stop offset=".5" stop-color="#5a5e67"/><stop offset=".75" stop-color="#2b2d33"/><stop offset="1" stop-color="#4a4e57"/></linearGradient></defs>'
    s = [g, rect(-180, -90, 180, 60, 'url(#hg)')]; BK = '#0f1013'
    for d in (-1, 1):
        for i in range(6): s.append(f'<path d="M{d*178},{-34+i*12} C{d*140},{-30+i*12} {d*120},{-10+i*9} {d*70},{-2+i*9}" fill="none" stroke="{BK}" stroke-width="{4.6-i*.35}"/>')       # speed lines sweeping forward
        s += [poly(smooth([(d*150, -58), (d*100, -54), (d*62, -46), (d*42, -34), (d*44, -17), (d*70, -18), (d*92, -26), (d*130, -34), (d*152, -44)], True), BK), claw(d*46, -28, 17, 0, '#5fc418'), monster(d*78, -41.5, 60, 9*d, -6*d)]
        s += [T_('OSCAR', 'arialB', d*80, 32, 52, 13, BK, 10*d, extra='opacity=".92"'), T_('ETIHAD', 'optima', d*44, 25, 13, 3, W, -18*d), T_('FxPro', 'bask', d*142, -39, 20, 5.2, W)]
    s += [visor(), strip(), okx(0, -25, 25, 7.6), rect(-11, 25.4, 11, 31.4, BK, 1.4), circ(-7, 28.4, 1.9, W), T_('QUAD LOCK', 'avenirB', 2.4, 28.4, 13, 2.3, W), android(0, 40, 24)]
    for x in (-180, 180): s += [star(x, -6, 15, 0, 19, BK, BK, BK, BK), T_('OP', 'arialB', x, -29, 14, 6, '#5c7690'), f'<ellipse cx="{x}" cy="-37" rx="9" ry="4" fill="{W}"/>']
    # crown: grey disc with the rainbow spark, black surround
    c = [f'<ellipse cx="0" cy="-2" rx="33" ry="37" fill="{BK}"/>', '<ellipse cx="0" cy="-3" rx="26" ry="30" fill="#5a5d66"/>', star(0, -8, 20, 0, 24, '#7fd13b', '#3f7df6', '#e8455f', '#f7c32e')]
    compose(81, ''.join(s), ''.join(c), 40)


if __name__ == '__main__': norris(); piastri(); print('helmets written')
