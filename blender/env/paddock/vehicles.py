"""Trackside vehicles and machines as Obj models (x right, y forward, z up, origin on the ground in the middle).
Outer sizes are published figures of the usual types (telehandler JCB 540 class, Silverado crew cab, medium box truck, Ford based ambulance, pumper, Sprinter); which exact type stood there is only seen for the
telehandler (JCB lettering, tsn 430.5) and roughly for the white pick-up and the trucks (tsn 405-407): estimated otherwise."""
from props import *
TYL = C(245, 178, 10); CAR = np.array([.70, .71, .72]); GLS = np.array([.030, .034, .040]); AMB = np.array([9., 3.4, .25]); LRED = np.array([7., .12, .08]); LBLU = np.array([.15, .5, 8.]); HL = grey(.55); PIP = lambda *k: k

def beacon(o, x, y, z, c=AMB, r=.07): o.cyl((x, y, z), (x, y, z + .05), r * 1.1, BLK, seg=8); o.cyl((x, y, z + .05), (x, y, z + .17), r, c, r * .8, seg=8, glow=True)
def lightbar(o, y, z, w, cs, h=.10, d=.26):
    n = len(cs); o.bx((-w / 2, y - d / 2, z), (w / 2, y + d / 2, z + .035), BLK)
    for i, c in enumerate(cs): x = -w / 2 + w * i / n; o.bx((x + .01, y - d / 2 + .01, z + .035), (x + w / n - .01, y + d / 2 - .01, z + .035 + h), c, .02, True)
def side(o, name, y0, y1, z0, z1, x, lum=.8):
    """The same picture on both sides, readable from both."""
    o.pic(name, (x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1), lum); o.pic(name, (-x, y1, z0), (-x, y0, z0), (-x, y0, z1), (-x, y1, z1), lum)
def arch(o, y, r, x, c=BLK): o.cyl((x, y, r), (x + (.006 if x > 0 else -.006), y, r), r * 1.15, c, seg=18)
def lamps(o, y, z, x, w=.34, h=.16, rear=False):
    s = -1 if rear else 1
    for k in (-1, 1): o.bx((k * x - w / 2, y - .03 * s, z), (k * x + w / 2, y + .015 * s, z + h), np.array([.30, .01, .01]) if rear else HL, .01)

@lru_cache(None)
def telehandler(lift=.62, ext=1.6, sling=True):
    """Yellow telescopic handler. lift = angle of the boom in radians, ext = how far the inner booms are out."""
    o = Obj('telehandler', ao=2.2)
    for y in (-1.42, 1.42): o.wheel(y, .62, .42, 1.17, rim=tuple(TYL), seg=20, k=.52); [o.ext([(y - .74, 1.16), (y + .74, 1.16), (y + .60, 1.34), (y - .60, 1.34)], .24, BLK, .02, x0=s * .95) for s in (-1, 1)]
    o.ext([(-2.45, .55), (2.25, .50), (2.45, .78), (2.40, 1.10), (1.2, 1.18), (-1.0, 1.18), (-2.55, 1.30)], .52, BLK, .04); o.bx((-1.0, -.72, .52), (1.0, .72, .80), DK, .03)
    o.ext([(-2.55, 1.05), (-1.65, 1.05), (-1.55, 1.55), (-1.75, 2.18), (-2.2, 2.22), (-2.55, 1.75)], .62, TYL, .05)   # rear frame with the boom pivot
    o.ext([(-1.15, .72), (.95, .72), (1.02, 1.12), (.80, 1.42), (-1.0, 1.52), (-1.2, 1.35)], .33, TYL, .05, x0=.80); o.pic('louvre', (1.135, -.75, .86), (1.135, .55, .86), (1.135, .55, 1.26), (1.135, -.75, 1.26), .8)   # engine pod on the right
    cab = [(-.98, .66), (.92, .66), (1.02, 1.30), (.70, 2.44), (-.86, 2.46), (-1.02, 1.5)]; o.ext(cab, .40, GLS, .04, x0=-.72)
    fr = [(-.98, .66), (.92, .66), (1.02, 1.30), (.70, 2.44), (-.86, 2.46), (-1.02, 1.5)]
    for x in (-1.12, -.32):
        for a, b in zip(fr, fr[1:] + fr[:1]): o.bar((x, *a), (x, *b), .07, BLK)
        o.bar((x, .02, .7), (x, -.02, 2.42), .06, BLK)
    o.bx((-1.16, -.90, 2.44), (-.28, .74, 2.52), BLK, .03); o.bx((-1.13, -.94, .66), (-.31, .90, 1.02), TYL, .03); beacon(o, -.74, -.6, 2.52); [o.bx((x - .08, .70, 2.36), (x + .08, .78, 2.48), grey(6.), 0, True) for x in (-1.0, -.45)]
    p = np.array([.02, -2.05, 1.98]); d = np.array([0, math.cos(lift), math.sin(lift)]); n = np.array([0, -math.sin(lift), math.cos(lift)]); L = 4.35
    o.bar(p, p + d * L, .30, TYL, .36); o.bar(p + d * (L - .02), p + d * (L + ext * .55), .24, TYL * .92, .29); o.bar(p + d * (L + ext * .5), p + d * (L + ext), .19, STL * .9, .23); q = p + d * (L + ext)
    a, b = p + d * 1.15, p + d * 2.9; x = .154; [o.pic('jcb', *(v if s > 0 else v[::-1]), lum=.75, uv=None if s > 0 else rect('jcb')[[1, 0, 3, 2]]) for s, v in ((1, [np.array([p[0] + x, *(a - n * .15)[1:]]), np.array([p[0] + x, *(b - n * .15)[1:]]), np.array([p[0] + x, *(b + n * .15)[1:]]), np.array([p[0] + x, *(a + n * .15)[1:]])]), (-1, [np.array([p[0] - x, *(a - n * .15)[1:]]), np.array([p[0] - x, *(b - n * .15)[1:]]), np.array([p[0] - x, *(b + n * .15)[1:]]), np.array([p[0] - x, *(a + n * .15)[1:]])]))]
    o.cyl((.02, -1.35, 1.35), tuple(p + d * 1.9 - n * .2), .075, STL, seg=8); o.bar(q, q + (0, .22, -.55), .20, BLK, .16); e = q + np.array([0, .30, -.62]); o.bx(e - (.55, .03, .22), e + (.55, .05, .26), BLK, .01)
    for s in (-1, 1): o.bx(e + (s * .34 - .06, .05, -.22), e + (s * .34 + .06, 1.15, -.17), DK)
    if sling:
        h = e + np.array([0, .62, -.18]); [o.tub([h + (s * .34, 0, 0), h + (s * .26, .04, -.42), h + (s * .04, .02, -.88)], .022, LIME, seg=5) for s in (-1, 1)]; o.bx(h + (-.06, -.05, -1.06), h + (.06, .07, -.86), STL)
    o.ext([(2.35, .55), (2.62, .60), (2.62, 1.0), (2.38, 1.02)], .95, TYL * .9, .03); lamps(o, 2.63, .78, .75, .2, .14); lamps(o, -2.56, 1.2, .45, .14, .3, True); o.pic('plate', (.25, -2.56, .9), (-.25, -2.56, .9), (-.25, -2.56, 1.02), (.25, -2.56, 1.02), .7)
    return o.shadow(-1.15, 1.15, -2.5, 2.6)

def cabbody(o, prof, hw, gl, paint, zb, tum=.16):
    """Car body from a side view, with glass panels gl = [(y, z) ...] drawn slightly outside. zb = belt line, above it the sides lean in."""
    H = lambda y, z: hw - max(0., z - zb) * tum; o.ext(prof, H, paint, .05)
    for q in gl:
        for s in (-1, 1): o.face([(s * (H(y, z) + .006), y, z) for y, z in q], GLS, n=(s, 0, .1))
    return H
def wind(o, H, a, b, k=.86, out=.012, col=GLS):   # glass across the front or the back between two points of the side view
    (y0, z0), (y1, z1) = a, b; n = np.array([0, z1 - z0, y0 - y1]); n = n / np.linalg.norm(n); n = n if n[1] * (1 if y0 + y1 > 2 * .0 else 1) > 0 or True else -n; o.face([(-H(y0, z0) * k, y0 + n[1] * out, z0 + n[2] * out), (H(y0, z0) * k, y0 + n[1] * out, z0 + n[2] * out), (H(y1, z1) * k, y1 + n[1] * out, z1 + n[2] * out), (-H(y1, z1) * k, y1 + n[1] * out, z1 + n[2] * out)], col, n=n if n[2] > -.2 else -n)

@lru_cache(None)
def pickup(kind='safety'):
    """Crew cab pick-up, 5.89 x 2.06 x 1.92 m."""
    o = Obj('pickup'); pt = CAR if kind != 'black' else grey(.03); red = C(190, 16, 28)
    o.ext([(-2.92, .46), (2.72, .42), (2.92, .60), (2.93, 1.02), (2.72, 1.16), (1.30, 1.24), (-.95, 1.26), (-.95, 1.05), (-2.92, 1.05)], .98, pt, .06)
    for s in (-1, 1): o.bx((s * .98, -2.92, 1.0), (s * .80, -.98, 1.36), pt, .03)
    o.bx((-.98, -2.93, .62), (.98, -2.84, 1.36), pt, .03); o.bx((-.80, -2.84, .98), (.80, -.98, 1.02), DK)
    H = cabbody(o, [(-1.05, 1.20), (1.42, 1.22), (.62, 1.86), (.30, 1.93), (-.72, 1.92), (-1.02, 1.80)], .96, [[(-.86, 1.32), (.02, 1.32), (.02, 1.78), (-.80, 1.78)], [(.10, 1.32), (1.14, 1.32), (.60, 1.76), (.10, 1.79)]], pt, 1.24, .22); wind(o, H, (1.36, 1.27), (.68, 1.81)); wind(o, H, (-1.055, 1.36), (-1.035, 1.78), out=-.012)
    for y in (-1.92, 1.82): arch(o, y, .42, .985); arch(o, y, .42, -.985)
    o.wheel(-1.92, .41, .30, 1.055); o.wheel(1.82, .41, .30, 1.055); o.pic('grille', (.62, 2.945, .66), (-.62, 2.945, .66), (-.62, 2.945, 1.02), (.62, 2.945, 1.02), .8); lamps(o, 2.93, .84, .78, .26, .18); lamps(o, -2.93, .92, .88, .16, .38, True); o.bx((-.98, 2.86, .44), (.98, 2.99, .62), DK, .03); o.bx((-.95, -3.02, .46), (.95, -2.9, .62), STL, .02)
    o.pic('plate', (.26, -2.94, .72), (-.26, -2.94, .72), (-.26, -2.94, .85), (.26, -2.94, .85), .7); [o.bx((s * .98, .98, 1.26), (s * 1.18, 1.10, 1.46), BLK, .02) for s in (-1, 1)]
    if kind == 'safety': side(o, 'safety', -.75, .85, .74, 1.12, .987, .75); side(o, 'chevron', -2.75, -2.42, .66, 1.24, .987, .7); lightbar(o, -.1, 1.94, 1.25, (AMB * .55, grey(.7), grey(.7), AMB * .55))
    if kind == 'marshal': side(o, 'cross', -.35, .15, .72, 1.18, .987, .8); lightbar(o, -.1, 1.94, 1.25, (LRED * .5, grey(.6), LBLU * .5)); [o.bx((x - .28, -2.6, 1.02), (x + .28, -1.9, 1.62), c, .03) for x, c in ((-.38, RED), (.36, DK))]
    return o.shadow(-.98, .98, -2.9, 2.9)

def truckcab(o, y0, pt, w=1.10, hood=True):
    """Medium truck cab whose back wall is at y0; returns the front end. The type with a bonnet as in tsn 405."""
    if hood:
        H = cabbody(o, [(y0, .62), (y0 + 2.9, .60), (y0 + 3.05, .85), (y0 + 3.0, 1.55), (y0 + 1.95, 1.72), (y0 + 1.45, 2.50), (y0 + 1.15, 2.62), (y0, 2.62)], w, [[(y0 + .42, 1.62), (y0 + 1.72, 1.62), (y0 + 1.36, 2.32), (y0 + .42, 2.36)]], pt, 1.6, .10); wind(o, H, (y0 + 1.93, 1.76), (y0 + 1.47, 2.47)); f = y0 + 3.05
        o.pic('grille', (.55, f + .012, .80), (-.55, f + .012, .80), (-.55, f - .02, 1.5), (.55, f - .02, 1.5), .9); lamps(o, f, .98, .82, .30, .26)
    else:
        H = cabbody(o, [(y0, .55), (y0 + 1.75, .52), (y0 + 1.86, .9), (y0 + 1.80, 1.62), (y0 + 1.52, 2.60), (y0 + 1.2, 2.72), (y0, 2.72)], w, [[(y0 + .35, 1.55), (y0 + 1.62, 1.55), (y0 + 1.40, 2.36), (y0 + .35, 2.36)]], pt, 1.5, .05); wind(o, H, (y0 + 1.81, 1.66), (y0 + 1.55, 2.52), .92); f = y0 + 1.86; lamps(o, f, .72, .78, .32, .2); o.bx((-.8, f - .02, .98), (.8, f + .01, 1.2), DK)
    o.bx((-w, f - .12, .42), (w, f + .10, .68), DK, .03); [o.bx((s * w, y0 + 1.5, 1.7), (s * (w + .22), y0 + 1.6, 2.2), BLK, .02) for s in (-1, 1)]; [o.bx((x - .06, y0 + 1.1, 2.6), (x + .06, y0 + 1.2, 2.66), AMB * .35, 0, True) for x in (-.6, -.2, .2, .6)]; return f

@lru_cache(None)
def boxtruck(L=9.0, col='white', hood=True):
    o = Obj('boxtruck', ao=2.4); pt = CAR if col == 'white' else grey(.055); cl = 3.05 if hood else 1.86; y1 = L / 2 - cl; box_ = L - cl - .08; o.bx((-1.22, -L / 2, 1.05), (1.22, y1 - .08, 3.55), pt if col == 'white' else grey(.62), .03)
    for s in (-1, 1): o.pic('ribs', *[(s * 1.224, y, z) for y, z in ((s * -(box_ / 2) + (y1 - .08 - L / 2) / 2, 1.15), (s * (box_ / 2) + (y1 - .08 - L / 2) / 2, 1.15), (s * (box_ / 2) + (y1 - .08 - L / 2) / 2, 3.45), (s * -(box_ / 2) + (y1 - .08 - L / 2) / 2, 3.45))], lum=.72)
    f = truckcab(o, y1, pt, 1.12, hood); o.bx((-.45, -L / 2 + .1, .62), (.45, y1 + 1.0, .95), BLK); o.pic('roller', (1.12, -L / 2 - .005, 1.12), (-1.12, -L / 2 - .005, 1.12), (-1.12, -L / 2 - .005, 3.42), (1.12, -L / 2 - .005, 3.42), .6); o.pic('chevron', (1.1, -L / 2 - .02, .72), (-1.1, -L / 2 - .02, .72), (-1.1, -L / 2 - .02, .98), (1.1, -L / 2 - .02, .98), .6); lamps(o, -L / 2, .98, 1.0, .2, .12, True)
    o.wheel(f - 1.0, .50, .28, 1.16, seg=18); o.wheel(-L / 2 + 1.75, .50, .55, 1.18, seg=18); o.wheel(-L / 2 + 2.85, .50, .55, 1.18, seg=18) if L > 8.5 else None; [o.cyl((x, -L / 2 + .02, 3.5), (x, -L / 2 - .01, 3.5), .035, LRED * .25, seg=6, glow=True) for x in (-.9, 0, .9)]
    return o.shadow(-1.2, 1.2, -L / 2, L / 2)
@lru_cache(None)
def rollback():
    """Recovery truck with a sliding flat bed, 8.2 m."""
    o = Obj('rollback', ao=2.2); L = 8.4; y1 = L / 2 - 3.05; pt = C(196, 18, 30); f = truckcab(o, y1, pt, 1.10); o.bx((-1.22, -L / 2 - .3, 1.02), (1.22, y1 - .15, 1.16), STL * .8, .01); [o.bx((s * 1.22, -L / 2 - .3, .98), (s * 1.16, y1 - .15, 1.24), DK) for s in (-1, 1)]; o.bx((-.45, -L / 2 + .2, .62), (.45, y1 + 1, 1.0), BLK); o.bx((-1.2, y1 - .28, 1.16), (1.2, y1 - .16, 2.25), DK, .02)
    for x in (-1.05, -.35, .35, 1.05): o.bar((x, y1 - .22, 1.2), (x, y1 - .22, 2.7), .06, DK)
    lightbar(o, y1 - .22, 2.70, 2.0, (AMB * .7, AMB * .5, grey(.5), AMB * .5, AMB * .7)); o.wheel(f - 1.0, .50, .28, 1.14); o.wheel(-L / 2 + 1.6, .50, .55, 1.18); lamps(o, -L / 2 - .3, .8, 1.0, .2, .14, True); o.bx((-1.15, -.9, .55), (-.6, .7, .98), pt, .02); o.bx((1.15, -.9, .55), (.6, .7, .98), pt, .02)
    return o.shadow(-1.2, 1.2, -L / 2, L / 2)
@lru_cache(None)
def ambulance():
    """Type I ambulance, 7.0 x 2.4 x 2.85 m."""
    o = Obj('ambulance', ao=2.4); pt = CAR; o.bx((-1.18, -3.5, .72), (1.18, .75, 2.85), pt, .05); H = cabbody(o, [(.70, .52), (3.30, .48), (3.48, .75), (3.42, 1.22), (2.35, 1.38), (1.72, 2.02), (1.40, 2.10), (.70, 2.10)], .99, [[(.86, 1.40), (2.12, 1.40), (1.66, 1.94), (.86, 1.98)]], pt, 1.36, .20); wind(o, H, (2.32, 1.42), (1.76, 1.98))
    red = C(196, 20, 28); [o.bx((s * 1.183, -3.48, 1.18), (s * 1.176, .74, 1.40), red) for s in (-1, 1)]; side(o, 'ambulance', -2.6, -.2, 1.52, 1.86, 1.187, .8); side(o, 'star', -.55, .35, 1.92, 2.72, 1.187, .8); [o.bx((s * 1.185, y, 2.0), (s * 1.178, y + .9, 2.55), GLS) for s in (-1, 1) for y in (-2.9, -1.75)]
    o.pic('chevron', (1.12, -3.505, .8), (-1.12, -3.505, .8), (-1.12, -3.505, 1.5), (1.12, -3.505, 1.5), .7); o.bx((-.95, -3.51, 1.6), (.95, -3.50, 2.4), GLS); lightbar(o, .62, 2.86, 2.1, (LRED * .6, LRED * .5, grey(.5), LRED * .5, LRED * .6), .12, .3); [o.bx((s * 1.10 - .10, y, 2.62), (s * 1.10 + .10, y + .22, 2.80), LRED * .5, .01, True) for s in (-1, 1) for y in (-3.52, .56)]
    for y, w in ((-2.05, .45), (2.45, .27)): o.wheel(y, .40, w, 1.255 if w > .3 else 1.065); [arch(o, y, .42, s * (1.186 if w > .3 else .995)) for s in (-1, 1)]
    o.pic('grille', (.55, 3.49, .62), (-.55, 3.49, .62), (-.55, 3.46, 1.1), (.55, 3.46, 1.1), .8); lamps(o, 3.46, .85, .76, .28, .22); lamps(o, -3.5, .98, 1.02, .16, .4, True); o.bx((-.98, 3.38, .42), (.98, 3.56, .62), DK, .02); return o.shadow(-1.15, 1.15, -3.5, 3.45)
@lru_cache(None)
def fireengine():
    """Pumper, 9.4 x 2.5 x 3.1 m, yellow-green as the county's engines."""
    o = Obj('fire', ao=2.4); pt = C(214, 222, 30); L = 9.4; o.ext([(1.0, .55), (4.45, .52), (4.70, .85), (4.66, 2.65), (4.45, 2.92), (1.0, 2.95)], 1.24, pt, .06); o.bx((-4.6, .0, 0), (-4.6, 0, 0), pt) if False else None
    o.bx((-1.24, -4.55, .62), (1.24, .15, 2.45), pt, .04); o.bx((-1.20, .15, .65), (1.20, 1.0, 2.75), STL, .03); H = lambda y, z: 1.24; wind(o, H, (4.68, 1.62), (4.67, 2.55), .92)
    for s in (-1, 1):
        for q in ((1.25, 2.35), (2.75, 3.85)): o.face([(s * 1.247, q[0], 1.62), (s * 1.247, q[1], 1.62), (s * 1.247, q[1], 2.5), (s * 1.247, q[0], 2.5)], GLS, n=(s, 0, 0))
        o.bx((s * 1.246, -4.5, 1.18), (s * 1.24, 4.5, 1.36), WHT); [o.pic('roller', *[(s * 1.247, yy, z) for yy, z in ((y - s * .55, 1.42), (y + s * .55, 1.42), (y + s * .55, 2.35), (y - s * .55, 2.35))], lum=.6) for y in (-3.8, -2.45, -1.1)]; o.bx((s * 1.02, -4.4, 2.45), (s * 1.12, .1, 2.85), STL * .8); [o.cyl((s * 1.205, .35 + .22 * k, 1.5 + .2 * (k % 2)), (s * 1.23, .35 + .22 * k, 1.5 + .2 * (k % 2)), .07, ALU, seg=8) for k in range(3)]
    for z in (2.9,): [o.bar((x, -4.3, z), (x, .6, z), .05, ALU) for x in (-.55, -.05)]; [o.bar((-.55, y, 2.9), (-.05, y, 2.9), .035, ALU) for y in np.arange(-4.1, .6, .42)]
    side(o, 'fire', 1.3, 3.3, 1.40, 1.60, 1.25, .8); o.pic('chevron', (1.2, -4.56, .7), (-1.2, -4.56, .7), (-1.2, -4.56, 2.35), (1.2, -4.56, 2.35), .7); lightbar(o, 3.6, 2.94, 2.2, (LRED * .7, LRED * .5, grey(.7), LRED * .5, LRED * .7), .13, .32); [o.bx((s * 1.1 - .1, -4.6, 2.45), (s * 1.1 + .1, -4.45, 2.65), LRED * .6, .01, True) for s in (-1, 1)]
    o.pic('grille', (.7, 4.712, .9), (-.7, 4.712, .9), (-.7, 4.70, 1.45), (.7, 4.70, 1.45), .9); lamps(o, 4.70, .95, .98, .34, .2); o.bx((-1.24, 4.5, .42), (1.24, 5.05, .72), STL, .04)
    for y, w in ((-2.6, .55), (3.35, .30)): o.wheel(y, .53, w, 1.315); [arch(o, y, .55, s * 1.248) for s in (-1, 1)]
    return o.shadow(-1.22, 1.22, -4.6, 4.9)
@lru_cache(None)
def van(col='white'):
    """High roof van, 5.93 x 2.02 x 2.7 m."""
    o = Obj('van', ao=2.2); pt = CAR if col == 'white' else grey(.055); H = cabbody(o, [(-2.95, .45), (2.72, .42), (2.96, .62), (2.90, .98), (2.30, 1.24), (1.62, 2.30), (1.20, 2.60), (.80, 2.68), (-2.85, 2.66), (-2.96, 2.4)], .99, [[(.98, 1.34), (2.04, 1.34), (1.56, 2.06), (.98, 2.08)]], pt, 1.25, .11); wind(o, H, (2.27, 1.30), (1.66, 2.25)); [o.bx((s * .996, y, .5), (s * .985, y + .02, 2.4), DK) for s in (-1, 1) for y in (-.45, .85)]
    for y in (-1.95, 1.72): o.wheel(y, .35, .26, 1.06); [arch(o, y, .36, s * .994) for s in (-1, 1)]
    o.bx((-.8, -2.965, 1.5), (.8, -2.95, 2.2), GLS); lamps(o, -2.95, 1.0, .88, .14, .5, True); lamps(o, 2.93, .80, .74, .3, .24); o.pic('grille', (.5, 2.965, .66), (-.5, 2.965, .66), (-.5, 2.935, .95), (.5, 2.935, .95), .8); return o.shadow(-.95, .95, -2.9, 2.85)
@lru_cache(None)
def suv(col='white', police=False):
    """Large SUV, 5.7 x 2.05 x 1.93 m."""
    o = Obj('suv'); pt = {'white': CAR, 'black': grey(.055), 'grey': grey(.16)}[col]; H = cabbody(o, [(-2.80, .46), (2.62, .42), (2.82, .62), (2.80, 1.02), (2.55, 1.14), (1.42, 1.22), (.72, 1.82), (.35, 1.92), (-2.35, 1.90), (-2.72, 1.3), (-2.84, 1.0)], .99, [[(-2.42, 1.30), (-1.25, 1.30), (-1.25, 1.78), (-2.25, 1.78)], [(-1.15, 1.30), (-.05, 1.30), (-.05, 1.78), (-1.15, 1.78)], [(.05, 1.30), (1.16, 1.30), (.68, 1.74), (.05, 1.78)]], pt, 1.22, .24); wind(o, H, (1.38, 1.26), (.76, 1.78)); wind(o, H, (-2.70, 1.36), (-2.40, 1.84), out=.012)
    for y in (-1.62, 1.70): o.wheel(y, .40, .30, 1.06); [arch(o, y, .41, s * .994) for s in (-1, 1)]
    o.pic('grille', (.55, 2.835, .64), (-.55, 2.835, .64), (-.55, 2.825, 1.0), (.55, 2.825, 1.0), .8); lamps(o, 2.82, .82, .78, .28, .16); lamps(o, -2.83, .95, .90, .14, .35, True)
    if police: lightbar(o, -.2, 1.93, 1.2, (LRED * .7, LRED * .5, LBLU * .5, LBLU * .7)); o.bx((-1.0, -1.1, .55), (1.0, .95, 1.2), WHT, .02)
    return o.shadow(-.95, .95, -2.75, 2.7)
@lru_cache(None)
def medical():
    """Medical car: four-door fastback (AMG GT 63 S 4MATIC+), 5.05 x 1.95 x 1.45 m, red like the safety car. The livery is estimated."""
    o = Obj('medical'); red = C(196, 14, 30); H = cabbody(o, [(-2.44, .34), (2.34, .30), (2.52, .46), (2.50, .70), (2.20, .84), (1.20, .97), (.38, 1.38), (-.30, 1.44), (-1.10, 1.40), (-2.00, 1.12), (-2.46, 1.04), (-2.52, .74)], .965, [[(-1.55, 1.02), (-.62, 1.00), (-.62, 1.35), (-1.12, 1.33)], [(-.54, 1.00), (.98, 1.00), (.36, 1.33), (-.30, 1.38), (-.54, 1.37)]], red, .97, .42)
    wind(o, H, (1.18, 1.00), (.42, 1.37)); wind(o, H, (-1.98, 1.15), (-1.18, 1.39), out=.012)
    for y in (-1.47, 1.48): o.wheel(y, .355, .29, 1.0); [arch(o, y, .355, s * .968) for s in (-1, 1)]
    o.bx((-.62, 2.50, .36), (.62, 2.53, .70), BLK, .02); lamps(o, 2.42, .70, .72, .34, .10); lamps(o, -2.50, .84, .66, .42, .06, True); lightbar(o, -.35, 1.44, 1.05, (C(255, 150, 20), WHT * .8, C(255, 150, 20)))
    for s in (-1, 1): o.bx((s * .972 - .004, -1.2, .56), (s * .972 + .004, .9, .74), WHT); o.bx((s * .92, .70, .98), (s * 1.10, .86, 1.10), BLK, .02)
    o.bx((-.50, 1.34, .965), (.50, 1.58, .975), WHT); return o.shadow(-.92, .92, -2.45, 2.45)
@lru_cache(None)
def cart(kind='golf'):
    """Golf cart (2.4 x 1.2 x 1.8 m) or the longer utility type with a load bed."""
    o = Obj('cart'); pt = WHT if kind == 'golf' else grey(.05); L = 1.2 if kind == 'golf' else 1.5; o.ext([(-L, .32), (L, .30), (L + .05, .62), (L - .25, .86), (L - .42, .88), (L - .50, .42), (.0, .42), (-.05, .66), (-L, .70)], .58, pt, .04); o.bx((-.52, -.45, .66), (.52, .02, .80), DK, .03); o.bx((-.52, -.52, .80), (.52, -.42, 1.18), DK, .03)
    for s in (-1, 1): o.bar((s * .54, L - .45, .86), (s * .52, L - .75, 1.76), .035, BLK); o.bar((s * .54, -.62, .68), (s * .52, -.60, 1.76), .035, BLK)
    o.bx((-.60, -.80, 1.76), (.60, L - .60, 1.82), pt if kind == 'golf' else BLK, .02); o.bar((-.24, L - .5, .8), (-.24, L - .75, 1.05), .03, BLK); o.cyl((-.24, L - .73, 1.02), (-.24, L - .77, 1.05), .16, BLK, seg=10)
    if kind != 'golf': o.bx((-.60, -L - .05, .70), (.60, -.60, .74), DK); [o.bx((s * .60, -L - .05, .72), (s * .57, -.60, .98), DK) for s in (-1, 1)]; o.bx((-.60, -L - .06, .72), (.60, -L - .02, .98), DK); o.join(bigextinguisher(), .2, -1.05, .52); beacon(o, 0, -.1, 1.82)
    for y in (-L + .38, L - .32): o.wheel(y, .235 if kind == 'golf' else .30, .18, .60, seg=12)
    lamps(o, L + .04, .56, .36, .16, .1); return o.shadow(-.58, .58, -L, L)
@lru_cache(None)
def scooter(col=(28, 30, 34)):
    o = Obj('scooter'); c = C(*col); [o.cyl((-.045, y, .24), (.045, y, .24), .24, BLK, seg=12) for y in (-.62, .62)]; o.ext([(-.80, .46), (-.15, .34), (.32, .32), (.40, .36), (.34, .44), (-.05, .46), (-.12, .70), (-.80, .78)], .14, c, .03); o.bx((-.13, -.72, .76), (.13, -.06, .86), BLK, .03); o.bar((0, .60, .3), (0, .40, 1.02), .08, c); o.bx((-.16, .38, .38), (.16, .46, .92), c, .02); o.bar((-.32, .36, 1.02), (.32, .36, 1.02), .03, BLK); o.bx((-.07, .43, .86), (.07, .52, .98), HL); return o.shadow(-.12, .12, -.7, .7)
@lru_cache(None)
def lighttower(on=True):
    """Trailer with a mast of 7.5 m and four LED panels."""
    o = Obj('lighttower', ao=1.4); y_ = TYL; o.bx((-.62, -1.0, .45), (.62, .9, 1.55), y_, .04); o.pic('louvre', (.625, -.6, .7), (.625, .5, .7), (.625, .5, 1.3), (.625, -.6, 1.3), .8); o.pic('louvre', (-.625, .5, .7), (-.625, -.6, .7), (-.625, -.6, 1.3), (-.625, .5, 1.3), .8); o.bar((0, .9, .45), (0, 1.9, .42), .08, DK); [o.bar((s * .6, y, .5), (s * 1.35, y * 1.25, .06), .05, DK) for s in (-1, 1) for y in (-.85, .75)]; o.wheel(-.05, .32, .2, .82, seg=12)
    for z0, z1, w in ((1.5, 3.7, .13), (3.6, 5.7, .10), (5.6, 7.5, .075)): o.bar((0, -.75, z0), (0, -.75, z1), w, STL)
    o.bar((-.85, -.75, 7.45), (.85, -.75, 7.45), .06, STL)
    for x in (-.66, -.22, .22, .66): o.bx((x - .19, -.84, 7.30), (x + .19, -.76, 7.62), BLK, .01); o.face([(x - .17, -.845, 7.33), (x + .17, -.845, 7.33), (x + .17, -.845, 7.60), (x - .17, -.845, 7.60)], grey(9.) if on else grey(.1), True, n=(0, -1, 0))
    return o.shadow(-.62, .62, -1.0, .9)
@lru_cache(None)
def generator(big=False):
    o = Obj('generator'); L, w, h = (1.9, .62, 1.75) if not big else (3.0, 1.1, 2.5); o.bx((-w, -L, .22), (w, L, h), WHT if big else C(60, 64, 70), .03); o.bx((-w, -L - .05, .05), (w, L + .05, .22), BLK)
    for s in (-1, 1): [o.pic('louvre', *[(s * (w + .005), y + s * q, z) for q, z in ((-.42, .5), (.42, .5), (.42, h - .4), (-.42, h - .4))], lum=.8) for y in np.linspace(-L + .7, L - .7, 2 if not big else 3)]
    o.cyl((0, -L * .6, h), (0, -L * .6, h + .3), .07, DK, seg=8); o.bx((w, L - .5, .8), (w + .02, L - .15, 1.2), DK); return o.shadow(-w, w, -L, L)
@lru_cache(None)
def tent(col=(18, 19, 21), w=3.0, walls=1):
    o = Obj('tent', ao=2.5); c = C(*col); a = w / 2; [o.bar((x, y, 0), (x, y, 2.15), .05, ALU) for x in (-a, a) for y in (-a, a)]; q = [(-a, -a), (a, -a), (a, a), (-a, a)]; top = (0, 0, 3.15)
    for i in range(4):
        p0, p1 = q[i], q[(i + 1) % 4]; m = np.array([p0[0] + p1[0], p0[1] + p1[1], 0]) / 2; o.face([(*p0, 2.40), (*p1, 2.40), top], c, n=m + (0, 0, 1.)); o.face([(*p0, 2.38), (*p1, 2.38), (0, 0, 3.1)], c * .5, n=-m - (0, 0, 1.)); o.face([(*p0, 2.12), (*p1, 2.12), (*p1, 2.41), (*p0, 2.41)], c, n=m); o.face([(*(np.array(p0) * .995), 2.12), (*(np.array(p1) * .995), 2.12), (*(np.array(p1) * .995), 2.41), (*(np.array(p0) * .995), 2.41)], c * .5, n=-m)
        if i < walls: o.face([(*p0, .05), (*p1, .05), (*p1, 2.12), (*p0, 2.12)], c * .9, n=m); o.face([(*(np.array(p0) * .99), .05), (*(np.array(p1) * .99), .05), (*(np.array(p1) * .99), 2.12), (*(np.array(p0) * .99), 2.12)], c * .6, n=-m)
    return o.shadow(-a, a, -a, a, .5)
@lru_cache(None)
def drum(r=.55, w=.62, col=(60, 40, 22)):
    """Cable drum standing on its rims."""
    o = Obj('drum'); c = C(*col); [o.cyl((s * w / 2, 0, r), (s * (w / 2 - .05), 0, r), r, c, seg=16) for s in (-1, 1)]; o.cyl((-w / 2 + .05, 0, r), (w / 2 - .05, 0, r), r * .72, BLK, seg=14, caps=False); [o.cyl((s * w / 2, 0, r), (s * (w / 2 + .02), 0, r), .08, STL, seg=8) for s in (-1, 1)]; return o.shadow(-w / 2, w / 2, -.25, .25)
@lru_cache(None)
def pallet(k=0):
    o = Obj('pallet'); o.bx((-.6, -.5, 0), (.6, .5, .14), C(120, 88, 54)); r = np.random.default_rng(k)
    if k % 3 == 0: [o.bx((-.58 + .4 * i, -.48 + .5 * j, .14 + .32 * l), (-.20 + .4 * i, .0 + .5 * j, .45 + .32 * l), C(150, 116, 74) * r.uniform(.8, 1.1), .01) for i in range(3) for j in range(2) for l in range(2 + (i + j + k) % 2)]
    elif k % 3 == 1: [tyre(o, (0, 0, .33 + .34 * i), 'z', .34, .34, wrap=BLK, seg=12, sides=(1,) if i == 2 else ()) for i in range(3)]
    else: o.bx((-.56, -.46, .14), (.56, .46, 1.15), C(30, 60, 130), .03); o.bx((-.58, -.48, .6), (.58, .48, .66), BLK)
    return o.shadow(-.6, .6, -.5, .5)
@lru_cache(None)
def waterbarrier(col=0):
    o = Obj('water'); o.ext([(-.26, 0), (.26, 0), (.26, .16), (.10, .48), (.08, .98), (-.08, .98), (-.10, .48), (-.26, .16)], 1.0, (C(214, 60, 24), C(232, 232, 230), C(250, 190, 20))[col], .03); return o.shadow(-1, 1, -.25, .25)
@lru_cache(None)
def block(): o = Obj('block'); o.ext([(-.30, 0), (.30, 0), (.30, .10), (.10, .38), (.08, .82), (-.08, .82), (-.10, .38), (-.30, .10)], 1.5, grey(.30), .02); return o.shadow(-1.5, 1.5, -.28, .28)
@lru_cache(None)
def toilet(col=(24, 90, 150)): o = Obj('toilet'); c = C(*col); o.bx((-.56, -.58, .05), (.56, .58, 2.1), c, .04); o.ext([(-.60, 2.1), (.60, 2.1), (.45, 2.32), (-.45, 2.32)], .58, WHT, .03); o.bx((-.36, .58, .2), (.36, .60, 1.95), c * .7, .01); return o.shadow(-.55, .55, -.55, .55)
@lru_cache(None)
def jib():
    """TV crane: tripod base, 6.5 m arm with counterweights and camera."""
    o = Obj('jib', ao=1.2); [o.bar((0, 0, .75), (.85 * math.cos(a), .85 * math.sin(a), .06), .07, DK) for a in (.5, 2.6, 4.7)]; o.bar((0, 0, .6), (0, 0, 1.55), .12, BLK); d = np.array([0, math.cos(.42), math.sin(.42)]); p = np.array([0, 0, 1.62]); a, b = p - d * 1.7, p + d * 5.4
    for s in (-.09, .09): o.bar(a + (s, 0, 0), b + (s, 0, 0), .035, STL); o.bar(a + (s, 0, .18), b + (s, 0, .18), .03, STL)
    [o.bar(p + d * k + (-.09, 0, 0), p + d * k + (.09, 0, .18), .02, DK) for k in np.arange(-1.6, 5.3, .5)]; [o.cyl(a + (x, 0, -.02), a + (x + .05, 0, -.02), .19, BLK, seg=12) for x in (-.28, -.21, .16, .23)]; o.bar(b, b - (0, 0, .5), .05, BLK); e = b - (0, 0, .62); o.bx(e - (.10, .20, .12), e + (.10, .20, .12), BLK, .02); o.cyl(e + (0, .20, 0), e + (0, .42, 0), .07, DK, seg=10)
    o.bx((.30, -1.2, .9), (.75, -.85, 1.2), BLK, .02); o.bar((.52, -1.02, 0), (.52, -1.02, .9), .05, DK); return o.shadow(-.4, .4, -.4, .4)
