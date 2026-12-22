"""Pit lane equipment as Obj models (x right, y forward, z up). Sizes are typical published or judged by eye from the 2026 footage: estimated unless noted."""
import math
from functools import lru_cache
from obj import *
from kit import srgb
C = lambda r, g, b: srgb(r, g, b); BLK = grey(.018); RUB = grey(.022); DK = grey(.045); STL = grey(.30); ALU = grey(.50); WHT = grey(.72); RED = C(200, 18, 30); YEL = C(250, 190, 0); LIME = C(205, 235, 20); ORG = C(250, 105, 12); GLW = grey(4.)

def tyre(o, c, ax, r=.355, w=.345, wrap=None, band=None, seg=14, sides=(-1, 1)):
    """One tyre; ax 'z' lying, 'x' standing. wrap = blanket colour, band = colour of the ring on the side wall."""
    c = np.asarray(c, float); d = np.array([0, 0, 1.]) if ax == 'z' else np.array([1., 0, 0]); u = np.array([1., 0, 0]) if ax == 'z' else np.array([0, 1., 0]); v = np.cross(d, u); g = np.arange(seg) * 2 * math.pi / seg; R = u * np.cos(g)[:, None] + v * np.sin(g)[:, None]; col = RUB if wrap is None else wrap; h = w / 2
    prof = [(-h, r * .90), (-h * .8, r), (h * .8, r), (h, r * .90)]
    for (a, p), (b, q) in zip(prof, prof[1:]):
        for i in range(seg): j = (i + 1) % seg; o.face([c + d * a + R[i] * p, c + d * a + R[j] * p, c + d * b + R[j] * q, c + d * b + R[i] * q], col, n=R[i] + R[j])
    for s in sides:
        rings = [(r * .90, 0., col), (r * .80, 0., np.asarray(band) if band is not None and wrap is None else col), (r * .72, .0, col), (r * .64, .0, None)]
        for (p, _, k), (q, _, _) in zip(rings, rings[1:]):
            for i in range(seg): j = (i + 1) % seg; o.face([c + d * s * h + R[i] * p, c + d * s * h + R[j] * p, c + d * s * h + R[j] * q, c + d * s * h + R[i] * q], k * .8, n=d * s)
        o.face([c + d * s * (h - .05) + R[i] * r * .64 for i in range(seg)], DK if wrap is None else col * .6, n=d * s)
    return o
BANDS = [C(225, 20, 30), C(245, 190, 0), C(235, 235, 235)]   # soft, medium, hard
@lru_cache(None)
def stack(n=5, wrapped=True, band=0):
    o = Obj('stack'); o.cyl((0, 0, .10), (0, 0, .15), .37, DK, seg=16); [o.cyl((x, y, 0), (x, y, .1), .04, STL, seg=6) for x in (-.24, .24) for y in (-.24, .24)]
    for k in range(n):
        z = .33 + k * .352; tyre(o, (0, 0, z), 'z', wrap=grey(.030) if wrapped else None, band=BANDS[band], sides=(1,) if k == n - 1 else ())
        if wrapped: [o.pic('blanket', *[(np.array([math.cos(a + e), math.sin(a + e), 0]) * .361 + (0, 0, z + q)) for e, q in ((-.38, -.06), (.38, -.06), (.38, .06), (-.38, .06))], lum=.9) for a in (math.pi / 2 + k * .35, -math.pi / 2 + k * .35)]
    return o.shadow(-.37, .37, -.37, .37)
@lru_cache(None)
def rack(wrapped=False, band=1, rows=2, n=3):
    """Trolley with standing tyres in two rows."""
    o = Obj('rack'); L = n * .74 / 2 + .05
    for lv in range(rows):
        z = .22 + lv * .80
        for x in (-.22, .22): o.bar((x, -L, z), (x, L, z), .035, STL)
        for k in range(n): tyre(o, (0, (k - (n - 1) / 2) * .735, z + .33), 'x', wrap=grey(.03) if wrapped else None, band=BANDS[band])
    for x in (-.22, .22):
        for y in (-L, L): o.bar((x, y, .1), (x, y, .22 + (rows - 1) * .8 + .55), .035, STL); o.cyl((x - .02, y, .06), (x + .02, y, .06), .06, BLK, seg=8)
    for y in (-L, L): o.bar((-.22, y, .22 + (rows - 1) * .8 + .55), (.22, y, .22 + (rows - 1) * .8 + .55), .035, STL)
    return o.shadow(-.2, .2, -L, L)
@lru_cache(None)
def cabinet(w=1.2, h=1.0, screen=True):
    """Tool cabinet on castors; the body takes the tint of the team."""
    o = Obj('cabinet'); o.bx((-w / 2, -.3, .10), (w / 2, .3, h), TINT, .015); o.bx((-w / 2 - .02, -.32, h), (w / 2 + .02, .32, h + .04), DK, .01); [o.cyl((x, y, .05), (x + .03, y, .05), .05, BLK, seg=8) for x in (-w / 2 + .08, w / 2 - .1) for y in (-.22, .22)]
    for sy in (-1, 1): [o.bx((-w / 2 + .05, sy * .3, z), (w / 2 - .05, sy * .312, z + .02), ALU) for z in np.arange(.24, h - .06, .15)]
    if screen: o.bar((0, 0, h), (0, 0, h + .32), .05, BLK); o.bx((-.27, -.02, h + .14), (.27, .02, h + .48), BLK, .008); o.pic('scr_data', (.25, .024, h + .16), (-.25, .024, h + .16), (-.25, .024, h + .46), (.25, .024, h + .46), .9, True); o.pic('scr_timing', (-.25, -.024, h + .16), (.25, -.024, h + .16), (.25, -.024, h + .46), (-.25, -.024, h + .46), .9, True)
    else: o.bx((-w / 2 + .1, -.15, h + .04), (-w / 2 + .5, .1, h + .20), STL, .02); o.bx((.08, -.18, h + .04), (.34, .12, h + .13), RED, .01)
    return o.shadow(-w / 2, w / 2, -.3, .3)
@lru_cache(None)
def pillar(team):
    """Cladding column between the two doors of a team: coloured body, white angled head with the logo (seen at Ferrari)."""
    o = Obj('pillar'); o.bx((-.36, -.30, 0), (.36, .30, 1.62), TINT, .04); o.ext([(-.34, 1.62), (.34, 1.62), (.44, 1.80), (.44, 2.42), (-.44, 2.52), (-.44, 1.80)], .46, WHT, .03)
    for s in (-1, 1): o.pic(f'head_{team}', *[(s * .463, s * y, z) for y, z in ((-.40, 1.84), (.40, 1.84), (.40, 2.38), (-.40, 2.38))], lum=.8); o.pic(f'head_{team}', *[(-s * x, s * .442, z) for x, z in ((-.43, 1.84), (.43, 1.84), (.43, 2.38), (-.43, 2.38))], lum=.8)
    o.bx((-.10, .30, .55), (.10, .315, .80), BLK); o.bx((.36, -.10, .5), (.375, .10, .9), BLK); o.cyl((-.40, .1, 1.35), (-.46, .1, 1.35), .13, STL, seg=12)
    return o.shadow(-.36, .36, -.3, .3)
@lru_cache(None)
def extinguisher(): o = Obj('ext'); o.cyl((0, 0, .02), (0, 0, .50), .075, RED, seg=12); o.cyl((0, 0, .50), (0, 0, .58), .075, RED, .025, seg=12); o.bx((-.03, -.09, .58), (.03, .06, .63), BLK); o.tub([(.03, .05, .6), (.10, .08, .45), (.09, .03, .2)], .013, BLK, 5); return o.shadow(-.08, .08, -.08, .08)
@lru_cache(None)
def bigextinguisher(): o = Obj('ext50'); o.cyl((0, 0, .22), (0, 0, .98), .15, RED, seg=14); o.cyl((0, 0, .98), (0, 0, 1.1), .15, RED, .05, seg=14); [o.cyl((s * .19, -.10, .16), (s * .25, -.10, .16), .16, BLK, seg=12) for s in (-1, 1)]; o.tub([(-.16, -.18, .3), (-.16, -.2, 1.15), (.16, -.2, 1.15), (.16, -.18, .3)], .016, BLK, 5); o.tub([(.05, .1, 1.1), (.2, .16, .8), (.12, .17, .45), (-.1, .17, .5), (-.12, .17, .85)], .018, BLK, 5); return o.shadow(-.2, .2, -.2, .16)
@lru_cache(None)
def gun():
    """Wheel gun in its floor cradle: white and silver wedge seen beside every wheel position at Williams."""
    o = Obj('gun'); o.ext([(-.28, 0), (.26, 0), (.26, .06), (.05, .17), (-.28, .13)], .09, WHT, .02); o.cyl((0, -.22, .22), (0, .16, .24), .05, DK, seg=10); o.cyl((0, .16, .24), (0, .26, .24), .035, ALU, seg=8); o.bx((-.02, -.16, .10), (.02, -.08, .22), BLK); return o.shadow(-.1, .1, -.28, .26)
@lru_cache(None)
def fan():
    """Cooling fans on a stand, red shrouds."""
    o = Obj('fan'); o.bar((0, 0, .06), (0, 0, 1.05), .04, STL); [o.bar((0, 0, .06), (math.cos(a) * .34, math.sin(a) * .34, .03), .035, STL) for a in (.5, 2.6, 4.7)]
    for x in (-.19, .19): o.cyl((x, -.08, .88), (x, .10, .88), .16, RED, seg=14, caps=False); o.face([(x + .16 * math.cos(a), .06, .88 + .16 * math.sin(a)) for a in np.arange(14) * 2 * math.pi / 14], DK, n=(0, 1, 0)); o.face([(x + .16 * math.cos(a), -.05, .88 + .16 * math.sin(a)) for a in np.arange(14) * 2 * math.pi / 14], DK, n=(0, -1, 0)); o.cyl((x, .05, .88), (x, .09, .88), .05, ALU, seg=8)
    return o.shadow(-.2, .2, -.2, .2)
@lru_cache(None)
def jack():
    """Lifting jack parked upright, yellow wheels."""
    o = Obj('jack'); o.bar((-.12, 0, .12), (-.12, -.5, 1.05), .035, DK); o.bar((.12, 0, .12), (.12, -.5, 1.05), .035, DK); o.bar((-.2, -.5, 1.05), (.2, -.5, 1.05), .04, BLK); o.bx((-.14, 0, .08), (.14, .42, .15), DK, .01); [o.cyl((s * .17, .02, .09), (s * .21, .02, .09), .09, YEL, seg=12) for s in (-1, 1)]; return o.shadow(-.2, .2, -.4, .4)
@lru_cache(None)
def stanchion(black=False): o = Obj('st'); o.cyl((0, 0, 0), (0, 0, .02), .16, BLK if black else ALU, .14, seg=12); o.cyl((0, 0, .02), (0, 0, .96), .028, BLK if black else ALU, seg=8); o.cyl((0, 0, .96), (0, 0, 1.0), .04, RED if black else ALU, seg=8); return o.shadow(-.14, .14, -.14, .14, .6)
@lru_cache(None)
def dolly(): o = Obj('dolly'); o.cyl((0, 0, .08), (0, 0, .16), .42, BLK, seg=18); o.cyl((0, 0, .16), (0, 0, .17), .40, DK, seg=18); [o.cyl((.3 * math.cos(a), .3 * math.sin(a), 0), (.3 * math.cos(a), .3 * math.sin(a), .08), .035, STL, seg=6) for a in (.8, 2.4, 3.9, 5.5)]; return o.shadow(-.42, .42, -.42, .42)
@lru_cache(None)
def handtruck(): o = Obj('truck'); [o.tub([(s * .22, 0, .1), (s * .22, -.10, .9), (s * .18, -.22, 1.2)], .017, RED, 5) for s in (-1, 1)]; [o.bar((-.22, -.01 - .1 * (z - .1) / .8, z), (.22, -.01 - .1 * (z - .1) / .8, z), .03, RED) for z in (.35, .65, .9)]; o.bx((-.25, 0, .03), (.25, .28, .05), RED); [o.cyl((s * .24, -.06, .15), (s * .31, -.06, .15), .15, BLK, seg=12) for s in (-1, 1)]; return o.shadow(-.3, .3, -.2, .28)
@lru_cache(None)
def wing(front=True):
    """Spare nose and front wing on a stand (front) or a rear wing assembly."""
    o = Obj('wing'); [o.bar((s * .45, y, .02), (s * .45, y, .52), .035, STL) for s in (-1, 1) for y in (-.25, .3)]; [o.bar((s * .45, -.25, .5), (s * .45, .3, .5), .035, STL) for s in (-1, 1)]
    if front:
        for z, y, c in ((.56, .42, TINT), (.61, .28, TINT), (.67, .15, DK)): o.bx((-.92, y - .09, z), (.92, y + .09, z + .018), c)
        for s in (-1, 1): o.ext([(-.02, .53), (.55, .53), (.55, .60), (.25, .80), (-.02, .82)], .012, TINT, 0, x0=s * .93)
        o.ext([(-.75, .70), (.40, .60), (.42, .70), (-.75, 1.0)], lambda y, z: .10 + .09 * np.clip((.4 - y) / 1.1, 0, 1), TINT, .03)
    else:
        o.bx((-.50, -.1, .9), (.50, .14, .93), TINT); o.bx((-.50, -.24, 1.02), (.50, -.10, 1.05), TINT); [o.ext([(-.3, .5), (.3, .5), (.3, 1.05), (-.3, 1.15)], .012, TINT, 0, x0=s * .51) for s in (-1, 1)]
    return o.shadow(-.8, .8, -.3, .5, .7)
@lru_cache(None)
def flightcase(w=1.1, d=.6, h=.75): o = Obj('case'); o.bx((-w / 2, -d / 2, .1), (w / 2, d / 2, .1 + h), grey(.03), .01); [o.bx((-w / 2 - .006, -d / 2 - .006, z), (w / 2 + .006, d / 2 + .006, z + .03), ALU) for z in (.1, .07 + h * .75, .07 + h)]; [o.bx((sx * w / 2 - .02, sy * d / 2 - .02, .1), (sx * w / 2 + .02, sy * d / 2 + .02, .1 + h), ALU) for sx in (-1, 1) for sy in (-1, 1)]; [o.cyl((x, y, .05), (x + .03, y, .05), .05, BLK, seg=8) for x in (-w / 2 + .1, w / 2 - .12) for y in (-d / 2 + .1, d / 2 - .1)]; return o.shadow(-w / 2, w / 2, -d / 2, d / 2)
@lru_cache(None)
def bottles(): o = Obj('gas'); [(o.cyl((x, y, .06), (x, y, 1.30), .11, (C(60, 60, 64), grey(.10), C(20, 60, 40))[(i + j) % 3], seg=10), o.cyl((x, y, 1.30), (x, y, 1.46), .11, STL, .03, seg=10)) for i, x in enumerate((-.25, 0, .25)) for j, y in enumerate((-.13, .13))]; [o.bar((-.4, y, z), (.4, y, z), .03, STL) for y in (-.27, .27) for z in (.5, 1.05)]; [o.bar((x, y, 0), (x, y, 1.1), .03, STL) for x in (-.4, .4) for y in (-.27, .27)]; o.bx((-.42, -.28, .03), (.42, .28, .06), DK); return o.shadow(-.4, .4, -.27, .27)
@lru_cache(None)
def shield(): o = Obj('shield'); o.pic('shield', (.38, 0, .55), (-.38, 0, .55), (-.38, 0, 1.5), (.38, 0, 1.5), 1.1, True); o.bx((-.40, -.05, .52), (.40, -.012, 1.52), BLK, .01); o.bar((0, -.03, 0), (0, -.03, .52), .05, DK); o.bx((-.3, -.2, 0), (.3, .14, .03), DK); return o.shadow(-.3, .3, -.2, .14)
@lru_cache(None)
def wedge(team): o = Obj('wedge'); o.ext([(-.42, 0), (.42, 0), (.42, .10), (-.30, .46), (-.42, .46)], .46, ALU, .02); a = np.array([.40, .118]), np.array([-.28, .455]); o.pic(f'head_{team}', (.40, a[0][0], a[0][1] + .012), (-.40, a[0][0], a[0][1] + .012), (-.40, a[1][0], a[1][1] + .012), (.40, a[1][0], a[1][1] + .012), .8); return o.shadow(-.46, .46, -.42, .42)
@lru_cache(None)
def tvcam():
    """Broadcast camera on a tripod."""
    o = Obj('cam'); [o.bar((0, 0, 1.15), (math.cos(a) * .55, math.sin(a) * .55, .02), .035, DK) for a in (.52, 2.62, 4.71)]; o.cyl((0, 0, 1.1), (0, 0, 1.28), .07, BLK, seg=10); o.bx((-.09, -.30, 1.28), (.09, .16, 1.52), BLK, .02); o.cyl((0, .16, 1.41), (0, .62, 1.41), .10, DK, seg=12); o.cyl((0, .62, 1.41), (0, .635, 1.41), .09, grey(.12), seg=12); o.bar((.05, -.2, 1.26), (.18, -.62, 1.12), .025, BLK); o.bx((-.1, -.38, 1.42), (.1, -.30, 1.56), BLK); o.bx((-.02, -.12, 1.52), (.02, .06, 1.62), BLK); return o.shadow(-.4, .4, -.4, .4, .5)
@lru_cache(None)
def cone(): o = Obj('cone'); o.bx((-.17, -.17, 0), (.17, .17, .025), ORG); [o.cyl((0, 0, a), (0, 0, b), .135 - .115 * a / .7, c, .135 - .115 * b / .7, seg=12, caps=b > .6) for a, b, c in ((.02, .22, ORG), (.22, .38, WHT), (.38, .50, ORG), (.50, .60, WHT), (.60, .71, ORG))]; return o.shadow(-.17, .17, -.17, .17, .6)
@lru_cache(None)
def bluecone(): o = Obj('bcone'); b = C(20, 90, 220); o.bx((-.14, -.14, 0), (.14, .14, .02), b); o.cyl((0, 0, .02), (0, 0, .48), .11, b, .02, seg=10); return o.shadow(-.14, .14, -.14, .14, .6)
@lru_cache(None)
def barrier(feet=True):
    """Crowd-control barrier, 2.4 m."""
    o = Obj('barrier'); o.tub([(-1.2, 0, .1), (-1.2, 0, 1.1), (1.2, 0, 1.1), (1.2, 0, .1)], .021, ALU, 6); o.bar((-1.2, 0, .2), (1.2, 0, .2), .03, ALU); [o.bar((x, 0, .2), (x, 0, 1.1), .016, ALU) for x in np.linspace(-1.05, 1.05, 14)]
    if feet: [o.bar((s * .95, -.28, .02), (s * .95, .28, .02), .04, ALU) for s in (-1, 1)]; [o.bar((s * .95, 0, .02), (s * .95, 0, .2), .03, ALU) for s in (-1, 1)]
    return o
@lru_cache(None)
def stool(): o = Obj('stool'); o.cyl((0, 0, 0), (0, 0, .03), .22, DK, .2, seg=12); o.cyl((0, 0, .03), (0, 0, .82), .03, STL, seg=8); o.bx((-.2, -.19, .82), (.2, .19, .89), BLK, .02); o.bx((-.19, -.20, .92), (.19, -.16, 1.18), BLK, .015); o.cyl((0, 0, .28), (0, 0, .30), .17, STL, seg=12); return o.shadow(-.2, .2, -.2, .2, .6)
# ---- lamps under the deck; x along the lap, y towards the track
@lru_cache(None)
def flood():
    """Black finned LED bar lighting the white band and the floor."""
    o = Obj('flood', floor=False); o.bx((-.62, -.14, 0), (.62, .14, .05), grey(.03)); [o.bx((x, -.12, .05), (x + .02, .12, .10), grey(.05)) for x in np.linspace(-.56, .54, 12)]; o.face([(-.60, -.12, -.003), (.60, -.12, -.003), (.60, .12, -.003), (-.60, .12, -.003)], grey(7.), True, n=(0, 0, -1)); o.face([(-.60, .143, .004), (.60, .143, .004), (.60, .143, .030), (-.60, .143, .030)], grey(3.4), True, n=(0, 1, 0)); o.bar((-.25, -.12, .07), (-.25, -.72, .10), .04, STL); o.bar((.25, -.12, .07), (.25, -.72, .10), .04, STL); return o
@lru_cache(None)
def redlamp():
    """Black box with the glowing F1 sign on the front and both sides."""
    o = Obj('red', floor=False); o.bx((-.19, -.11, -.46), (.19, .11, -.03), grey(.02), .012); o.bx((-.21, -.13, -.03), (.21, .13, .06), grey(.03)); lum = np.array([4.2, 4.6, 3.6])
    o.pic('f1lamp', (.17, .115, -.44), (-.17, .115, -.44), (-.17, .115, -.05), (.17, .115, -.05), lum, True); [o.pic('f1lamp', (s * .195, s * -.10, -.44), (s * .195, s * .10, -.44), (s * .195, s * .10, -.05), (s * .195, s * -.10, -.05), lum * .8, True) for s in (-1, 1)]; [o.bar((s * .12, 0, .06), (s * .12, -.10, .22), .03, STL) for s in (-1, 1)]; o.bar((0, -.1, .2), (0, -.6, .2), .035, STL); return o
@lru_cache(None)
def mover(on=1.):
    """Moving-head light on a yoke."""
    o = Obj('mover', floor=False); o.bx((-.19, -.15, -.13), (.19, .15, 0), grey(.02), .015); [o.bar((s * .19, 0, -.11), (s * .19, .02, -.46), .05, grey(.025), .13) for s in (-1, 1)]; a, b = np.array([0, -.12, -.33]), np.array([0, .24, -.56]); d = (b - a) / np.linalg.norm(b - a); o.cyl(a, a + d * .22, .13, grey(.03), .155, seg=12); o.cyl(a + d * .22, b, .155, grey(.03), .15, seg=12, caps=False); g = np.arange(12) * math.pi / 6; x = np.array([1., 0, 0]); y = np.cross(d, x); o.face([b - d * .015 + (x * math.cos(t) + y * math.sin(t)) * .145 for t in g], np.array([.10, .12, .16]), True, n=d); o.face([b - d * .010 + (x * math.cos(t) + y * math.sin(t)) * .085 for t in g], np.array([1.6, 2.1, 2.8]) * on, True, n=d); [o.bar((s * .1, 0, 0), (s * .1, -.05, .18), .03, STL) for s in (-1, 1)]; o.bar((0, -.05, .18), (0, -.6, .2), .035, STL); return o
