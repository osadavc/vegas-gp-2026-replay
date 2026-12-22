"""Writes the SF-26 artwork (Las Vegas 2026) as flat SVG views in design-frame mm. Run: uv run --with fonttools python blender/cars/ferrari/make_livery.py
Positions come from rectified Las Vegas photos (see research/cars/ferrari/dossier.md)."""
import json, math, os
import marks as M
from marks import put
OUT = os.path.join(M.HERE, 'livery'); RED, WHITE, CARBON, BLUE, FBLUE = '#C8130E', '#F6F6F4', '#0D0D0D', '#1F4FCB', '#2B6BE4'
GREEN, TRED, TWHITE, INK = '#1E9E4A', '#E3261D', '#F4F4F4', '#17171A'
WEAVE = '<defs><pattern id="cw" width="6" height="6" patternUnits="userSpaceOnUse"><rect width="6" height="6" fill="#131315"/><path d="M0 0H3L6 3V6H3L0 3Z" fill="#19191B"/></pattern></defs>'
P = lambda pts: 'M' + 'L'.join(f'{x:g} {y:g}' for x, y in pts)


def smooth(pts, n=6):
    """Centripetal-ish Catmull-Rom so that stripes have no corners."""
    q = [pts[0], *pts, pts[-1]]; o = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n): t = i/n; o.append(tuple(.5*(2*b[k] + (c[k]-a[k])*t + (2*a[k]-5*b[k]+4*c[k]-d[k])*t*t + (3*b[k]-a[k]-3*c[k]+d[k])*t**3) for k in (0, 1)))
    return o + [pts[-1]]


def write(name, box, body, defs=''):
    if name not in ('decal_chin', 'decal_inlet') and not name.startswith('helmet'):   # soften by half a texel: the bake samples one point per texel, sharp edges came out as steps
        r = .62 if name.startswith('decal') else .5; x, y, w, h = box; defs += f'<filter id="aa" filterUnits="userSpaceOnUse" x="{x}" y="{y}" width="{w}" height="{h}" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="{r}"/></filter>'; body = ['<g filter="url(#aa)">', *body, '</g>']
    open(os.path.join(OUT, name + '.svg'), 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(map(str, box))}">{defs}\n' + '\n'.join(body) + '\n</svg>\n')
def field(pts, red=18, white=23):                                               # white field, red pinstripe, white pinstripe
    d = P(pts) + 'Z'; return [f'<path d="{d}" fill="{WHITE}" stroke="{WHITE}" stroke-width="{2*(red+white)}" stroke-linejoin="round"/>', f'<path d="{d}" fill="{WHITE}" stroke="{RED}" stroke-width="{2*red}" stroke-linejoin="round"/>', f'<path d="{d}" fill="{WHITE}"/>']


# ------------------------------------------------------------------ paint lines, shared with the geometry (build.py uses SPLIT for a character line)
SPLIT = [(950, 243, 650), (1050, 272, 645), (1200, 330, 641), (1400, 382, 638), (1570, 400, 636), (1700, 402, 635), (1845, 395, 632), (1930, 380, 628), (2044, 345, 623), (2142, 320, 623), (2252, 302, 637), (2359, 288, 660), (2431, 270, 678), (2499, 201, 687), (2568, 131, 691), (2644, 68, 716), (2716, 22, 780), (2789, 11, 876), (2850, 5, 950)]
POD_CLEAR = [(950, 716), (1300, 712), (1400, 700), (1500, 676), (1570, 662), (1650, 658), (1860, 652), (2100, 650), (2200, 648), (2270, 640)]     # higher than any surface outside the line, by the width of the stripes
CHASSIS_LOW = [(-1300, 243), (-1180, 245), (-950, 283), (-700, 345), (-500, 385), (-330, 425), (-150, 468), (0, 488), (280, 500), (600, 507), (985, 507), (985, 700)]


PANEL = json.load(open(os.path.join(M.HERE, 'marks', 'panel.json')))              # fasteners and panel joints (x, y, z, normal) read from a calibrated Las Vegas photo, left side


def panel(view, sg):
    """Joints and fasteners as thin shapes on the surface, drawn in the projection that paints this spot: 'side', 'top' or 'field' (the white field decal)."""
    q = (lambda p: (p[0]*sg, -p[2])) if view == 'side' else (lambda p: (p[0], p[1]*sg)); X3 = lambda a, b: (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]); U = lambda v: (lambda n: tuple(c/n for c in v))(math.sqrt(sum(c*c for c in v)) or 1)
    lim = lambda x: next((y0 + (y1-y0)*(x-x0)/(x1-x0) for (x0, y0, _), (x1, y1, _) in zip(SPLIT, SPLIT[1:]) if x0 <= x <= x1), 0) + 30
    def here(p): side = 2.4*abs(p[4]) >= p[5]; return side if view == 'side' else not side if view == 'top' else abs(p[2]-620) < 86 and p[0] < 2110 and p[1] < lim(p[0])
    b = []
    for l, w in [(l, 2.2) for l in PANEL['joints']]:
        if abs(l[0][0]-1847) < 4: w = 7                                         # the open step where the engine cover starts
        l = [[a[k] + (c[k]-a[k])*i/6 for k in range(6)] for a, c in zip(l, l[1:]) for i in range(6)] + [l[-1]]
        for a, c in zip(l, l[1:]):
            if not here(a): continue
            t = U([c[k]-a[k] for k in range(3)]); s = U(X3(t, a[3:])); e = [k*.7 for k in t]; f = lambda p, d, g: q([p[k] + s[k]*w/2*d + e[k]*g for k in range(3)]); b.append(f'<path d="{P([f(a, 1, -1), f(c, 1, 1), f(c, -1, 1), f(a, -1, -1)])}Z" fill="{"#0D0D0E" if w > 3 else "#77787A"}"/>')
    if view == 'side': b.append(f'<circle cx="{-172*sg}" cy="-529" r="9" fill="#F2D81A"/><circle cx="{-172*sg}" cy="-529" r="4.4" fill="#1C1C1E"/>')                     # yellow-ringed fastener above the nose camera pod
    for p in PANEL['dots']:
        if here(p): n = p[3:]; u = U(X3(n, (1, 0, .01))); v = X3(n, u); r = 4.4; b.append(f'<path d="{P([q([p[k] + r*(math.cos(i*.3927)*u[k] + math.sin(i*.3927)*v[k]) for k in range(3)]) for i in range(16)])}Z" fill="#1C1C1E"/>')
    return b


def side(sg):
    """sg +1: left side (nose left), -1: right side (nose right)."""
    X = lambda x: x*sg; b = []
    # chassis carbon below the red
    low = [(X(x), -z) for x, z in CHASSIS_LOW]
    b.append(f'<rect x="{-1300 if sg > 0 else -1900}" y="-1200" width="3200" height="1200" fill="{RED}"/>')              # the chassis part is carbon by default
    b.append(f'<path d="{P(low + [(X(1010), -700), (X(1010), 0), (X(-1300), 0)])}Z" fill="{CARBON}" data-part="chassis"/>')
    # white field over cockpit and engine cover
    s = [(X(x), -z) for x, z in POD_CLEAR + [(x, z) for x, _, z in SPLIT if x > 2300]]; b.append(f'<path d="{P([*smooth(s), (X(2850), -960), (X(2850), -1190), (X(950), -1190)])}Z" fill="{WHITE}"/>')     # stripes: decal_field and decal_rear
    L = lambda svg, x0, x1, z, rot=0, h=1, skew=0, attr='': put(svg, X((x0+x1)/2), -z, abs(x1-x0), rot*sg, h, skew, attr)
    b += [L(M.rmille(), 252, 702, 561, -1.1), L(M.shield(), 776, 860, 574), L(M.omr(), 452, 636, 443)]
    b += [L(M.unicredit(), -676, -371, 421, -9)]
    b += panel('side', sg) + [put(M.puma(), X(1346), -545, -119 if sg > 0 else 119, 0, 1)]
    b += [L(M.shell(rim=.03), 1551, 1844, 432, 0, .87), L(M.cevalog(), 2034, 2400, 364, 0)]
    b += [L(M.path(M.text('ZCG', 'helm', sx=1.12), INK), 1824, 1961, 985), L(M.shell(rim=.02), 1998, 2050, 775)]
    b.append(put(M.hp(BLUE, WHITE), X(2345), -872, 284, 0, .945))
    for n in ('16', '44'): b.append(L(M.path(M.traced('s'+n), WHITE), 2884, 3240, 784, attr=f'data-driver="{n}"'))
    b.append(f'<path d="{P([(X(1797), -983), (X(1820), -983), (X(1808), -1006)])}Z" fill="#F5C518" stroke="#222" stroke-width="2"/>')
    box = (-1300, -1200, 5700, 1200) if sg > 0 else (-4400, -1200, 5700, 1200); write('side_'+('L' if sg > 0 else 'R'), box, b)


def top():
    b = []; s = [(x, y) for x, y, _ in SPLIT]
    b.append(f'<rect x="-1300" y="-420" width="3200" height="840" fill="{RED}"/>')
    f = [(634, 0), (634, 118), (650, 146), (700, 165), (800, 196)]; half = smooth(f) + smooth(s)
    fl = half + [(x, -y) for x, y in half[::-1]]; b.append(f'<path d="{P(fl)}Z" fill="{WHITE}"/>'); mark = len(b)
    F = lambda svg, x, w, y=0, h=1, sk=0, attr='': put(svg, x, y, w, 90, h, sk, attr); D = lambda svg, x, w, y=0, h=1, rot=0: put(svg, x, y, w, -90+rot, h)
    b += [F(M.shield(), -1180, 27), F(M.unicredit_stack(), -948, 150), F(M.genesys(), -825, 172), F(M.path(M.traced('pirelli'), WHITE), -744, 200), F(M.path(M.traced('whoop'), WHITE), -662, 188), F(M.bingx(), -565, 178), F(M.ibm(), -465, 176), F(M.shell(rim=.034), -280, 214)]
    b += [F(M.path(M.traced('s'+n), WHITE), -25, 253, 0, 1.36, attr=f'data-driver="{n}"') for n in ('16', '44')]
    b += [F(M.zyn(), 162, 232, 0, .92), f'<rect x="206" y="-116" width="13" height="232" fill="{WHITE}" transform="translate(-97 0)"/>', F(M.bitdef(), 330, 268)]
    # Peroni panel: reads from the cockpit
    ink = lambda t, fo, **k: M.path(M.text(t, fo, **k), INK)
    b += [D(ink('Peroni', 'copper'), 822, 296, 0, 1.0), D(ink('NASTRO AZZURRO', 'demi', track=.12), 864, 290), D(ink('0.0', 'copper'), 902, 122, 0, .75), D(ink('%', 'demi'), 896, 26, -84)]
    b += [put(M.badge(), 709, 136, 58, -90)]
    b += [put(M.cevalog(INK), 1084, s_*234, 112, (180 if s_ > 0 else 0) + 5*s_) for s_ in (1, -1)] + [put(M.ambipar('#3A3C40'), 1291, 281 if s_ > 0 else -263, 134, (180 if s_ > 0 else 0) + 16*s_) for s_ in (1, -1)]
    write('top', (-1300, -1000, 5700, 2000), b + panel('top', 1) + panel('top', -1)); write('decal_field', (590, -450, 1530, 900), field(fl, 16, 20) + b[mark:] + panel('field', 1) + panel('field', -1))


def front_rear():
    b = [f'<rect x="-420" y="-700" width="840" height="457" fill="{RED}"/>', f'<rect x="-300" y="-1200" width="600" height="460" fill="{WHITE}"/>']; write('front', (-1000, -1200, 2000, 1200), b)
    write('rear', (-1000, -1200, 2000, 1200), [f'<rect x="-420" y="-640" width="840" height="0" fill="{RED}"/>'])


def wings():
    b = []
    for s in (1, -1):
        a = 70 if s > 0 else 110; b.append(put(M.path(M.traced('rayban'), WHITE), -1012, s*368, 345, a)); b.append(put(M.shellword(), -778, s*352, 388, 90 - s*21.5)); b.append(put(M.hp(BLUE, WHITE, WHITE), -632, s*355, 114, 90 - s*18))
    write('wing_front', (-1300, -1000, 1000, 2000), b)
    for sg, n, o in ((1, 'L', 'R'), (-1, 'R', 'L')):                           # yellow-ringed fasteners on the inner side of the endplate that faces this view
        write(f'side_{n}.fw_endplate_{o}', (-1100, -450, 750, 400) if sg > 0 else (350, -450, 750, 400), [f'<circle cx="{x*sg}" cy="{-z}" r="{r}" fill="{c}"/>' for x, z in ((-659, 323), (-496, 332), (-659, 240), (-497, 248)) for r, c in ((10, '#F2D81A'), (6, '#8C7F16'), (3.2, '#F2D81A'))])
    # rear wing from behind: blue flap underside with IBM; from above: HP discs on the flap
    z0, z1 = 832, 934
    write('rear.rw[12]', (-1000, -1200, 2000, 1200), [f'<rect x="-385" y="{-z1-20}" width="770" height="{z1-z0+40}" fill="{FBLUE}" data-part="rw_flap"/>', put(M.ibm(WHITE), 0, -883, 274, 0, .95)])
    write('top.rw[12]', (3400, -700, 900, 1400), [put(M.hp(BLUE, WHITE, WHITE), 3952, s*275, 150, 90) for s in (1, -1)])


def endplates(sg):
    X = lambda x: x*sg; b = []; R = lambda x0, x1, z0, z1, c: f'<rect x="{min(X(x0), X(x1)):g}" y="{-z1:g}" width="{abs(x1-x0):g}" height="{z1-z0:g}" fill="{c}"/>'
    f, r = (GREEN, TRED) if sg > 0 else (TRED, GREEN)
    b += [R(3560, 3766, 903, 960, f), R(3766, 3937, 903, 960, TWHITE), R(3937, 4110, 903, 960, r)]                       # rear wing top strip
    b.append(put(M.pennzoil(), X(3844), -826, 200))
    pe = lambda t, fo, **k: M.path(M.text(t, fo, **k), WHITE)
    b += [put(pe('Peroni', 'copper'), X(3872), -743, 290), put(pe('NASTRO AZZURRO', 'demi', track=.1), X(3880), -706, 250), put(pe('0.0', 'copper'), X(3893), -668, 88), put(pe('%', 'demi'), X(3893)+58, -676, 20)]
    q = lambda x0, x1, z, dz, c: f'<path d="{P([(X(x0), -z), (X(x1), -(z+dz)), (X(x1), -(z+dz)-20), (X(x0), -z-20)])}Z" fill="{c}"/>'    # front wing: UniCredit and the low tricolour
    b += [put(M.unicredit(), X(-634), -299, 294, -1.6*sg), q(-1008, -905, 119, 2, f), q(-800, -673, 125, 2, TWHITE), q(-671, -501, 127, 6, r)]
    write('endplates_'+('L' if sg > 0 else 'R'), (-1300, -1200, 5700, 1200) if sg > 0 else (-4400, -1200, 5700, 1200), b)


def on_halo(P, w, x0, off):
    """Bend a word along the right half of the halo ring: starts at x0, its middle runs `off` mm outside the inner edge of the ring."""
    I = smooth([(1172, 135), (1202, 174), (1243, 212), (1297, 244), (1352, 261), (1420, 269), (1489, 272), (1600, 273)], 10); K = []
    for a, b, c in zip(I, I[1:], I[2:]): dx, dy = c[0]-a[0], c[1]-a[1]; n = math.hypot(dx, dy); K.append((b[0] - dy/n*off, b[1] + dx/n*off, dx/n, dy/n))
    i = next(i for i, k in enumerate(K) if k[0] >= x0); S = [0.]; K = K[i:]
    for a, b in zip(K, K[1:]): S.append(S[-1] + math.hypot(b[0]-a[0], b[1]-a[1]))
    def at(p): s = (p[0]+.5)*w; j = max(1, next((j for j, v in enumerate(S) if v >= s), len(S)-1)); t = (s-S[j-1])/(S[j]-S[j-1]); x, y, tx, ty = (a + (b-a)*t for a, b in zip(K[j-1], K[j])); u = -p[1]*w; return x - ty*u, -(y + tx*u)
    return [[at(p) for p in q] for q in P]


def halo_mirrors():
    q = [(1106, -93), (1090, -55), (1082, 0), (1090, 55), (1106, 93), (1146, 74), (1140, 36), (1138, 0), (1140, -36), (1146, -74)]
    b = [f'<rect x="600" y="-400" width="1300" height="800" fill="url(#cw)"/>', f'<path d="{P(q)}Z" fill="{WHITE}" stroke="{WHITE}" stroke-width="4" stroke-linejoin="round"/>', put(M.hp(BLUE, WHITE), 1109, 0, 50, -90), put(M.hp(BLUE, WHITE, WHITE), 1025, 4, 108, 90)]
    b += [put(M.bitdef(), 1447, 283, 116, 184), put(M.bitdef(), 1474, -283, 116, -4), put(M.shell(rim=.03), 1206, 208, 44, 222), put(M.pennzoil(), 1165, 153, 62, 232), put(M.ibm(), 1170, -157, 88, -52), M.path(on_halo(M.text('RICHARD MILLE', 'hel', track=.03, sx=1.12), 176, 1226, 28), WHITE)]
    write('top.halo', (600, -400, 1300, 800), b, WEAVE)
    for sg in (1, -1):                                                         # halo sides: DXC, then flag and driver name
        X = lambda x: x*sg; c = [f'<rect x="{600 if sg > 0 else -1900}" y="-950" width="1300" height="350" fill="url(#cw)"/>']
        for n, nm, fl in (('16', 'C.LECLERC', M.flag_mc()), ('44', 'L.HAMILTON', M.flag_uk())): c.append(f'<g data-driver="{n}">' + put(fl, X(1584 if sg > 0 else 1752), -(771 if sg > 0 else 752), 28, 6*sg) + put(M.path(M.text(nm, 'helit', track=.02), WHITE), X(1680 if sg > 0 else 1656), -(761 if sg > 0 else 764), 150, 6*sg) + '</g>')
        write('side_'+('L' if sg > 0 else 'R')+'.halo', (600, -950, 1300, 350) if sg > 0 else (-1900, -950, 1300, 350), c, WEAVE)
        n = 'L' if sg > 0 else 'R'; write(f'top.mirror_{n}', (900, -750, 300, 1500), [put(M.zyn(), 1040, sg*582, 116, -90 - 14*sg, .95)])
        write(f'top.mirror_arm_{n}', (900, -750, 300, 1500), [put(M.bingx(), 998, sg*284, 112, -90)])
    for sg, n in ((1, 'L'), (-1, 'R')): write(f'side_{n}.nose_pod_{n}', (-400, -600, 300, 250) if sg > 0 else (100, -600, 300, 250), [put(M.fia(), -244*sg, -478, 116, 0, .56)])
    write('front.mirror_L', (400, -900, 400, 300), [put(M.zyn(), 585, -733, 90, 0)]); write('front.mirror_R', (-800, -900, 400, 300), [put(M.zyn(), -585, -733, 90, 0)])


def boards():
    for sg, n in ((1, 'L'), (-1, 'R')): write(f'side_{n}.board_{n}', (600, -550, 850, 550) if sg > 0 else (-1450, -550, 850, 550), [put(M.ambipar('#D9D9D9'), sg*932, -136, 268, 0)])


# ------------------------------------------------------------------ helmets: x = azimuth (deg, + = driver's left), y = -elevation
def suit(k, c): return {'heart': f'<path d="M0 .5C-.62 .05 -.52 -.45 -.25 -.45C-.1 -.45 0 -.33 0 -.22C0 -.33 .1 -.45 .25 -.45C.52 -.45 .62 .05 0 .5Z" fill="{c}"/>', 'diamond': f'<path d="M0 -.52L.36 0L0 .52L-.36 0Z" fill="{c}"/>',
    'spade': f'<path d="M0 -.5C.12 -.22 .48 -.08 .46 .16C.44 .36 .16 .38 .05 .22C.06 .36 .1 .44 .17 .5H-.17C-.1 .44 -.06 .36 -.05 .22C-.16 .38 -.44 .36 -.46 .16C-.48 -.08 -.12 -.22 0 -.5Z" fill="{c}"/>',
    'club': f'<circle cy="-.25" r=".23" fill="{c}"/><circle cx="-.24" cy=".1" r=".23" fill="{c}"/><circle cx=".24" cy=".1" r=".23" fill="{c}"/><path d="M-.05 0H.05C.05 .3 .1 .42 .18 .5H-.18C-.1 .42 -.05 .3 -.05 0Z" fill="{c}"/>'}[k]
def neon(d, w=1.5):
    w *= 1.3; return f'<path d="{d}" fill="none" stroke="#6DBB1E" stroke-width="{w*2.3}" opacity=".45" stroke-linecap="round" stroke-linejoin="round"/><path d="{d}" fill="none" stroke="#C9EE2A" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/><path d="{d}" fill="none" stroke="#F6FF9A" stroke-width="{w*.32}" stroke-linecap="round" stroke-linejoin="round"/>'


def tangent(polys, az, el, w, fill):
    """Shape on the plane that touches the shell at (az, el): no stretching near the crown. w in degrees of arc."""
    a, e, k = math.radians(az), math.radians(el), math.radians(w); C = (math.cos(e)*math.cos(a), math.cos(e)*math.sin(a), math.sin(e)); R = (-math.sin(a), math.cos(a), 0); U = (-math.sin(e)*math.cos(a), -math.sin(e)*math.sin(a), math.cos(e)); out = []
    for q in polys:
        o = []
        for (x0, y0), (x1, y1) in zip(q, q[1:] + q[:1]):
            for i in range(4):
                x, y = (x0 + (x1-x0)*i/4)*k, -(y0 + (y1-y0)*i/4)*k; v = [C[j] + R[j]*x + U[j]*y for j in range(3)]; o.append((az + (math.degrees(math.atan2(v[1], v[0])) - az + 180) % 360 - 180, -math.degrees(math.atan2(v[2], math.hypot(v[0], v[1])))))
        out.append(o)
    return M.path(out, fill)


def crown44():
    """Hamilton's crown: rainbow glitter oval with the perplexity mark, drawn flat (up = forward, degrees from the pole) and wrapped over the top as a picture."""
    import base64, io, numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    k, R = 16, 56; n = 2*R*k; g = (np.arange(n)+.5)/k - R; X, Y = np.meshgrid(g, -g)          # X to the car's right seen from behind, Y forwards. Holographic foil: bands along the car, their order shifts a little with Y
    pal = [(-44, (206, 214, 78)), (-37, (120, 214, 74)), (-29, (58, 196, 92)), (-21, (72, 190, 150)), (-14, (118, 160, 196)), (-8, (184, 146, 170)), (-2, (196, 128, 96)), (4, (206, 178, 78)), (10, (120, 194, 62)), (17, (44, 160, 74)), (25, (34, 132, 118)), (32, (60, 120, 168)), (39, (168, 128, 152)), (45, (198, 140, 104))]
    t = X + 3*np.sin(Y/15) - .10*(Y-6)*np.sign(X)*np.minimum(abs(X)/20, 1); c = np.stack([np.interp(t, [p for p, _ in pal], [v[j] for _, v in pal]) for j in range(3)], -1); c = c + 26*np.exp(-((Y-8+X*.25)/9)**2)[..., None]
    rng = np.random.default_rng(44); sp = np.asarray(Image.fromarray((rng.random((n//3, n//3))*255).astype('u1')).resize((n, n), 0), float)/255; c = np.clip(c + (sp[..., None]-.5)*20 + (sp[..., None] > .985)*75, 0, 255); q = (abs(X)/42)**2.2 + (abs(Y-4)/np.where(Y > 4, 47, 35))**2.2
    im = Image.fromarray(np.dstack([c, (q < 1)*255]).astype('u1')); ring = Image.fromarray(((q > .955) & (q < 1.0)).astype('u1')*255); im.paste((70, 40, 42, 255), mask=ring); ring = Image.fromarray(((q >= 1.0) & (q < 1.05)).astype('u1')*255); im.paste((240, 242, 240, 255), mask=ring)
    box = Image.new('L', (n, n)); ImageDraw.Draw(box).rounded_rectangle([(-27+R)*k, (R-6.5)*k, (27+R)*k, (R+9.5)*k], 2*k, fill=205); im.paste((186, 188, 190, 255), mask=box)
    ic = M.perplexity_polys(); w = M.text('perplexity', 'demi'); nic = len(ic) - len(M.text('perplexity', 'medium')); ic = M.move(ic[:nic], 0, .19*62, 62); L = Image.new('L', (n*2, n*2)); dl = ImageDraw.Draw(L)
    for p in M.move(ic, 0, -20, 1.2): dl.polygon([((x+R)*k*2, (y+R)*k*2) for x, y in p], fill=255)
    P = M.move(w, 0, 1.5, 49); ar = [sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(p, p[1:]+p[:1])) for p in P]; sgn = max(ar, key=abs)
    for v, p in zip(ar, P): dl.polygon([((x+R)*k*2, (y+R)*k*2) for x, y in p], fill=255 if v*sgn > 0 else 0)
    im.paste((38, 36, 42, 255), mask=L.resize((n, n), 1)); return wrap(Image.fromarray(np.roll(np.asarray(im), 7*k, 0)), k, R)          # 7 degrees back: in the race stills the whole mark shows from the T-camera


def wrap(im, k, R):
    """Flat crown picture (k pixels per degree, half size R degrees) laid over the pole, as a strip of the azimuth/elevation map."""
    import base64, io, numpy as np
    from PIL import Image
    n = 2*R*k; a = np.asarray(im); W, H = 2880, 440; az = np.radians((np.arange(W)+.5)/W*360 - 180); rr = (np.arange(H)+.5)/8                        # 0..55 degrees from the pole
    u = (-np.sin(az)[None]*rr[:, None] + R)*k; v = (-np.cos(az)[None]*rr[:, None] + R)*k; o = a[np.clip(v.astype(int), 0, n-1), np.clip(u.astype(int), 0, n-1)].astype('u1'); f = io.BytesIO(); Image.fromarray(o).save(f, 'PNG')
    return f'<image x="-180" y="-90" width="360" height="55" preserveAspectRatio="none" href="data:image/png;base64,{base64.b64encode(f.getvalue()).decode()}"/>'


def crown16():
    """Leclerc's crown (seen in the T-camera stills): red and white stripe towards the front, neon edges, neon arc behind it with hooked ends, thin white seam."""
    from PIL import Image, ImageDraw, ImageFilter
    k, R = 16, 56; n = 2*R*k; q = lambda pts: [((x+R)*k, (R-y)*k) for x, y in pts]; im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    edge = [(12.5, 46), (13, 36), (14, 26), (16, 15)]; d.polygon(q([(-x, y) for x, y in edge] + [(0, 14), (0, 47)]), fill=(200, 22, 24, 255)); d.polygon(q(edge + [(0, 14), (0, 47)]), fill=(240, 240, 236, 255))
    arc = smooth([(-33, -22), (-43, -12), (-45, 0), (-38, 8), (-22, 13), (0, 14.5), (22, 13), (38, 8), (45, 0), (43, -12), (33, -22)], 12); L = [smooth(edge, 8), smooth([(-x, y) for x, y in edge], 8), arc]
    d.line(q(smooth([(-26, 6), (0, 9), (26, 6)], 10)), fill=(225, 225, 222, 255), width=9)
    for x in (-2.6, 2.6): d.rectangle([*q([(x-1.2, 10.4)])[0], *q([(x+1.2, 7.4)])[0]], fill=(235, 235, 232, 255))
    g = Image.new('L', (n, n)); gd = ImageDraw.Draw(g)
    for l, w in zip(L, (2.6, 2.6, 5)): gd.line(q(l), fill=150, width=int(w*k), joint='curve')
    g = g.filter(ImageFilter.GaussianBlur(14)); im.alpha_composite(Image.merge('RGBA', [Image.new('L', (n, n), c) for c in (109, 187, 30)] + [g])); d = ImageDraw.Draw(im)
    for w, c in ((1., (201, 238, 42, 255)), (.35, (246, 255, 154, 255))):
        for l, m in zip(L, (1.3, 1.3, 2.6)): d.line(q(l), fill=c, width=int(w*m*k), joint='curve')
    return wrap(im, k, R)


def helmet(n):
    import random
    rnd = random.Random(int(n)); b = []; K = lambda svg, az, el, w, rot=0, sq=1.: f'<g transform="translate({az} {-el}) rotate({rot}) scale({w/max(.3, math.cos(math.radians(el))):.4g} {w*sq:.4g})">{svg}</g>'
    if n == '16':
        b.append('<rect x="-180" y="-90" width="360" height="150" fill="#08090A"/>')
        for i in range(120):                                                    # card suits in glitter: green on track, gold sparkle
            az, el = rnd.uniform(-180, 180), rnd.uniform(-20, 58); c = rnd.choice(['#2F7A3A', '#3E8F46', '#55762B', '#8A7A2E', '#1F5A2C']); b.append(K(suit(rnd.choice(['heart', 'diamond', 'spade', 'club']), c), az, el, rnd.uniform(6, 9), rnd.uniform(-12, 12)))
        b += [neon('M-60 -52C-40 -46 -20 -44 0 -44S40 -46 60 -52C74 -58 90 -58 104 -50'), neon('M-60 -52C-74 -58 -90 -58 -104 -50'), crown16()]
        for s in (1, -1): b += [neon(f'M{s*38} -13C{s*42} -26 {s*48} -30 {s*58} -33S{s*92} -35 {s*112} -31'), neon(f'M{s*62} 24C{s*78} 16 {s*96} 14 {s*118} 18S{s*142} 6 {s*138} -6', 1.2), neon(f'M{s*150} -40C{s*138} -44 {s*132} -34 {s*142} -30S{s*158} -22 {s*148} -14', 1.1)]
        # lower band: red over white, neon Vegas script on the back
        for s in (1, -1): b.append(f'<path d="M{s*180} 14H{s*104}L{s*96} 24H{s*180}Z" fill="#B5161A"/><path d="M{s*180} 24H{s*96}L{s*88} 44H{s*180}Z" fill="#EFEFEC"/>'); b.append(K(M.path(M.text('JULES' if s > 0 else 'PAPÀ', 'demi'), '#2a2a2a'), s*136, -34, 13)); b.append(K(M.path(M.text('#JB17', 'boldit'), '#E9E9E9'), s*42, 52, 12))
        for dx in (0, 360, -360): v = M.move(M.text('Vegas', 'script'), 180+dx, 0, 64, 52); b.append(M.path(v, None, '#7CC520', 3.4)); b.append(M.path(v, '#0A0B0B', '#D8F236', 1.5))
        for dx in (0, -360): b += [f'<ellipse cx="{180+dx}" cy="24" rx="19" ry="8" fill="#F2F2F0" stroke="#111" stroke-width=".8"/>', K(M.path(M.text('BELL', 'black', sx=1.2), '#D5281E'), 180+dx, -23, 24)]
        b += [K(M.hp(BLUE, WHITE, WHITE), 157, 50, 10), K(M.peroni('#F0F0F0'), 158, 35, 26), K(M.path(M.text('NGK', 'heavy'), '#F0F0F0'), -157, 49, 24), K(M.path(M.text('SPARK PLUGS', 'black'), '#F0F0F0'), -157, 41, 24)]
        ink, num = '#F2F2F2', M.path(M.traced('s16'), '#F4F4F2', '#0a0a0a', .06)
    else:
        b.append('<rect x="-180" y="-90" width="360" height="150" fill="#D4D8D5"/>')
        dots = ''.join(f'<rect x="{rnd.uniform(-180, 180):.1f}" y="{rnd.uniform(-90, 60):.1f}" width=".55" height=".5" fill="{rnd.choice(["#ECEFED", "#A2A6A4", "#D6DEDB", "#A9B6C0", "#CFC9B8", "#FBFCFB", "#D9B7C9", "#AED6BE"])}"/>' for _ in range(5200)); b.append(dots)
        b += [f'<rect x="{x}" y="-74" width="{w}" height="134" fill="url(#st)" opacity="{o}"/>' for x, w, o in ((160, 26, .62), (-200, 26, .62), (112, 18, .3), (-134, 20, .3))]      # the foil throws one coloured streak down the back
        g = '<linearGradient id="st" x1="0" x2="1"><stop offset="0" stop-color="#E9C8D6" stop-opacity="0"/><stop offset=".2" stop-color="#E3A9C4"/><stop offset=".4" stop-color="#EBD9A0"/><stop offset=".6" stop-color="#A6DDAE"/><stop offset=".8" stop-color="#A3C4E8"/><stop offset="1" stop-color="#A3C4E8" stop-opacity="0"/></linearGradient><linearGradient id="rb" x1="0" x2="1"><stop offset="0" stop-color="#0E3F2A"/><stop offset=".18" stop-color="#1E8F43"/><stop offset=".36" stop-color="#8FA52A"/><stop offset=".5" stop-color="#C8A83A"/><stop offset=".62" stop-color="#B0402E"/><stop offset=".78" stop-color="#7A5CA0"/><stop offset="1" stop-color="#14606A"/></linearGradient><linearGradient id="gs" x1="0" x2="1"><stop offset="0" stop-color="#7A2A1C"/><stop offset=".25" stop-color="#6E8C22"/><stop offset=".5" stop-color="#1F9440"/><stop offset="1" stop-color="#0F5C66"/></linearGradient><linearGradient id="gl" x1="1" x2="0"><stop offset="0" stop-color="#7A2A1C"/><stop offset=".25" stop-color="#6E8C22"/><stop offset=".5" stop-color="#1F9440"/><stop offset="1" stop-color="#0F5C66"/></linearGradient>'
        def band(d, f): return f'<path d="{d}" fill="{f}" stroke="#121314" stroke-width="1.7" stroke-linejoin="round"/><path d="{d}" fill="none" stroke="#E7EAE6" stroke-width=".55" stroke-linejoin="round"/>'
        b += [band('M-15 -18L-20 -46L-34 -66L-70 -78H70L34 -66L20 -46L15 -18Q0 -14 -15 -18Z', 'url(#rb)')]
        for s in (1, -1):
            u = 'url(#gs)' if s > 0 else 'url(#gl)'; T = lambda p: 'M' + 'L'.join(f'{s*x} {y}' for x, y in p) + 'Z'
            b += [band(T([(26, -48), (40, -66), (150, -66), (120, -54), (60, -56), (34, -52)]), u), band(T([(58, -21), (128, -21), (118, -9), (74, -8)]), u), band(T([(76, -4), (124, -5), (114, 6), (84, 7)]), u), band(T([(70, 10), (118, 10), (106, 20), (66, 21)]), u), band(T([(26, 28), (40, 26), (118, 26), (110, 44), (30, 44)]), u), band(T([(20, 9), (46, 7), (52, 16), (0, 19), (0, 11)]), 'url(#rb)')]
            for k, (x, e, m) in enumerate(((94, 15, 3), (100, -1, 3), (96, -15, 1))):
                for j in range(m): b.append(K('<path d="M0 -.5L.13 -.16L.5 -.16L.2 .06L.31 .42L0 .2L-.31 .42L-.2 .06L-.5 -.16L-.13 -.16Z" fill="#E9ECE8"/>', s*(x+j*6), e, 6))
            b.append(K(M.path(M.traced('s44'), '#F4F6F3', '#4A4D4D', .05), s*146, 26, 15))
        b += [crown44(), *[K(M.hp(BLUE, WHITE, WHITE), a, 41, 19, 180) for a in (180, -180)]]
        ink, num = '#141416', ''; b.insert(0, f'<defs>{g}</defs>')
    # marks common to both, mirrored in position but not in reading direction
    b.append(K(M.shield(), 0, 31, 19))
    for s in (1, -1):
        b += [K(M.unicredit(), s*70, 41, 48), K(M.bitdef(ink), s*76, 29, 44)]
        if num: b += [K(num, s*104, -4, 34), K(M.path(M.traced('rayban'), ink), s*96, 16, 20), K(M.path(M.text('VISTAJET', 'demi'), ink), s*72, -30, 20), K(M.path(M.text('Riva', 'script'), ink), s*118, 14, 10)]
        b.append(K(M.ibm(ink), s*48, -36, 14))
    b += [K(M.shell(rim=.02), -14.6, -31, 7), K(M.path(M.text('V-Power', 'bold'), ink), 4, -31, 22), K(M.path(M.text('VISTAJET' if n == '44' else 'BingX', 'demi'), ink), 0, -39, 22)]
    # visor strip: white centre with HP, coloured ends with Richard Mille
    c = '#D6121A' if n == '44' else '#0B0B0C'; b += [f'<path d="M-66 -13H66V-4H-66Z" fill="{c}"/>', '<path d="M-31 -13H31L28 -4H-28Z" fill="#F3F3F1"/>', K(M.hp(BLUE, WHITE), 0, 8.6, 7.4), *[K(M.rmille(), s*48, 8.6, 25) for s in (1, -1)]]
    write(f'helmet_{n}', (-180, -90, 360, 150), b)


REAR = (2470, 180, 730)                                                         # centre of the rear stripe decals
CFG = {'base': RED, 'team': 'ferrari', 'drivers': {'16': {'code': 'LEC', 'helmet_base': '#08090A'}, '44': {'code': 'HAM', 'helmet_base': '#8E9290'}},
 'parts': {'halo': {'base': CARBON}, 'halo_in': {'base': CARBON, 'views': []}, 'cover': {'base': '#0B0B0C', 'views': []}, 'fw*': {'base': CARBON}, 'rw*': {'base': CARBON}, 'arm_*': {'base': CARBON, 'views': []}, 'rw0': {'base': CARBON, 'views': []}, 'fw_footplate_*': {'base': CARBON, 'views': []}, 'fw_diveplane_*': {'base': CARBON, 'views': []}, 'board_*': {'base': CARBON}, 'mirror_*': {'base': RED}, 'mirror_arm_*': {'base': RED}, 'mirror_foot_*': {'base': RED, 'views': []}, 'nose_pod_*': {'base': '#0E0E0F'}, 'hub_ring': {'base': '#E8D21D', 'views': []}, 'chassis': {'base': CARBON}, 'fin': {'base': WHITE}, 'airbox': {'base': WHITE}, 'headrest': {'base': WHITE, 'views': []}},
 'finish': {CARBON: [.55, 0.], '#0B0B0C': [.22, 0.]}, 'default_finish': [.27, 0.],
 'decals': [{'file': 'decal_field.svg', 'at': [1355, 0, 620], 'dir': 'top', 'size': [1530, 900], 'parts': ['body', 'chassis'], 'depth': 86, 'min_facing': .12}] + [{'file': f'decal_rear_{n}.svg', 'at': [REAR[0], s*REAR[1], REAR[2]], 'dir': [0, s, 1], 'up': [0, 0, 1], 'size': [820, 820], 'parts': ['body', 'fin'], 'depth': 150} for n, s in (('L', 1), ('R', -1))] + [{'file': 'decal_unicredit.svg', 'at': [2850, 270*s, 599], 'dir': [.05, .74*s, .67], 'up': [0, 0, 1], 'size': [560, 190], 'parts': ['body'], 'depth': 110, 'min_facing': .2} for s in (1, -1)]
  + [{'file': 'decal_chin.svg', 'at': [-1207, 0, 206], 'dir': [-1, 0, 0], 'up': [0, 0, 1], 'size': [240, 80], 'parts': ['chassis'], 'depth': 90, 'min_facing': .02}] + [{'file': 'decal_rayban.svg', 'at': [1456, 226*s, 709], 'dir': [-.75, 0, .66], 'up': [0, 0, 1], 'size': [110, 60], 'parts': ['chassis'], 'depth': 36, 'min_facing': .5} for s in (1, -1)] + [{'file': 'decal_vantage.svg', 'at': [-46, 305*s, 584], 'dir': 'top', 'rot': -90 + 15*s, 'size': [210, 40], 'parts': ['arm_*'], 'depth': 60} for s in (1, -1)] + [{'file': f'decal_dxc_{n}.svg', 'at': [1224, 284*s, 846], 'dir': [-.44, .72*s, .53], 'up': [0, 0, 1], 'size': [200, 80], 'parts': ['halo'], 'depth': 60, 'min_facing': .15} for n, s in (('L', 1), ('R', -1))]
  + [{'file': 'decal_inlet.svg', 'at': [1450, 300*s, 330], 'dir': [0, s, 0], 'size': [920, 540], 'parts': ['chassis'], 'depth': 160, 'min_facing': .2} for s in (1, -1)] + [{'file': f'decal_window_{n}.svg', 'at': [1892, 112*s, 812], 'dir': [0, .8*s, .6], 'up': [0, 0, 1], 'size': [180, 170], 'parts': ['body', 'airbox'], 'depth': 70} for n, s in (('L', 1), ('R', -1))] + [{'file': 'decal_ibm.svg', 'at': [1951, 345*s, 681], 'dir': [.12, .84*s, .53], 'up': [0, 0, 1], 'size': [204, 126], 'parts': ['body'], 'depth': 70} for s in (1, -1)] + [{'file': 'decal_zyn.svg', 'at': [1645, 376*s, 678], 'dir': [0, .9*s, .43], 'up': [0, 0, 1], 'size': [140, 62], 'parts': ['body', 'chassis'], 'depth': 60} for s in (1, -1)]}


def decals():
    v = put(M.path([[(-.5, -.5), (.5, -.5), (.06, .52)], [(-.19, -.31), (.02, .16), (.2, -.31)]], '#F0F0F0'), -.415, 0, .15); write('decal_vantage', (-105, -20, 210, 40), [put(v + M.path(M.move(M.text('vantage', 'demi'), .09, .02, .8), '#F0F0F0'), 0, 0, 200)])
    write('decal_unicredit', (-280, -85, 560, 170), [put(M.unicredit(), 0, 0, 502)]); write('decal_rayban', (-55, -30, 110, 60), [put(M.path(M.traced('rayban'), INK), 0, 0, 96)]); write('decal_chin', (-120, -40, 240, 80), [f'<rect x="-120" y="-40" width="240" height="80" fill="{CARBON}"/>']); write('decal_inlet', (-460, -270, 920, 540), [f'<rect x="-460" y="-270" width="920" height="540" fill="{CARBON}"/>'])
    for sg, n in ((1, 'L'), (-1, 'R')): write('decal_dxc_'+n, (-100, -40, 200, 80), [put(M.dxc(), 0, 0, 178, 10*sg, 1.25)])
    for sg, n in ((1, 'L'), (-1, 'R')):                                        # roll hoop window with the extinguisher pull, seen square to the surface
        w = smooth([(-66, 45), (-50, 62), (-20, 68), (18, 64), (42, 43), (57, 14), (68, -12), (66, -32), (55, -47), (30, -55), (-5, -58), (-45, -58), (-61, -50), (-68, -30), (-69, 10), (-66, 45)])
        write('decal_window_'+n, (-90, -95, 180, 170), [f'<path d="{P([(sg*x, -y) for x, y in w])}Z" fill="#0B0B0C"/>', f'<circle cx="{-17*sg}" cy="-7" r="43" fill="none" stroke="#D3D3D3" stroke-width="3"/><circle cx="{-17*sg}" cy="-7" r="39.5" fill="none" stroke="#C9252B" stroke-width="5"/>', put(M.path(M.text('E', 'hel'), '#C9252B', '#EDEDED', .13), -19*sg, -7, 37), f'<g transform="translate({-22*sg} -50) rotate({4*sg})"><ellipse rx="29" ry="8" fill="#26272A" stroke="#B9BABC" stroke-width="1.6"/><path d="M{-8*sg} -4V4M{2*sg} -4V4" stroke="#D9D9DA" stroke-width="3"/><path d="M{12*sg} -4V4" stroke="#C9252B" stroke-width="3"/></g>'])
    write('decal_ibm', (-102, -63, 204, 126), [put(M.ibm('#36383D'), 0, 0, 200, 0, 100/200/M.height(M.text('IBM', 'slab', track=.03, sx=1.18)))]); write('decal_zyn', (-70, -31, 140, 62), [f'<rect x="-66" y="-29" width="132" height="6" fill="{INK}"/>', put(M.zyn('#C8130E'), 0, 3, 128)])


def rear_stripes(sg):
    """The stripes behind x 2330, seen at 45 degrees from above the shoulder, where shelf and flank both show."""
    k = math.sqrt(.5); L = smooth([(sg*(x-REAR[0]), -k*((z-REAR[2]) - (y-REAR[1]))) for x, y, z in SPLIT if x > 2040], 8); L = [q for q in L if sg*q[0] > 2090-REAR[0]]; inn = []
    for i, (x, y) in enumerate(L): a, c = L[max(i-1, 0)], L[min(i+1, len(L)-1)]; dx, dy = c[0]-a[0], c[1]-a[1]; n = math.hypot(dx, dy) or 1; inn.append((x + sg*dy/n*48, y - sg*dx/n*48))
    st = lambda c, w: f'<path d="{P(L)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"/>'
    write('decal_rear_'+('L' if sg > 0 else 'R'), (-410, -410, 820, 820), [st(WHITE, 82), st(RED, 36), f'<path d="{P(L + inn[::-1])}Z" fill="{WHITE}"/>'])


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); [os.remove(os.path.join(OUT, f)) for f in os.listdir(OUT) if f.endswith('.svg')]
    for s in (1, -1): side(s); endplates(s); rear_stripes(s)
    top(); front_rear(); wings(); halo_mirrors(); boards(); decals()
    for n in ('16', '44'): helmet(n)
    json.dump(CFG, open(os.path.join(OUT, 'livery.json'), 'w'), indent=1); print('wrote', len(os.listdir(OUT)), 'files in', OUT)
