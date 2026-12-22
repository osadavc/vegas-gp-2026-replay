"""Landmarks, part 1: Sphere, Wynn, Fashion Show, Treasure Island, Venetian and Palazzo, Hard Rock site."""
from parts import *

# ------------------------------------------------------------------ Sphere
@hero('w976405284')
def sphere():
    p = osm_poly('w976405284'); cx, cy = p.centroid.x, p.centroid.y; z = gz(cx + 60, cy); r = 78.5; c = (cx, cy, z + 112 - r); NODES['sphere_screen'] = dict(t=c, chunk='sphere', extras=dict(radius=r))
    with use('sphere', 'sphere_screen'):
        n, m = 128, 64; th = np.linspace(-math.pi / 2, math.pi / 2, m + 1); ph = np.linspace(0, 2 * math.pi, n + 1); N = np.stack([np.outer(np.cos(th), np.cos(ph)), np.outer(np.cos(th), np.sin(ph)), np.outer(np.sin(th), np.ones(n + 1))], 2).reshape(-1, 3)
        uv = np.stack([np.tile(ph / (2 * math.pi), m + 1), np.repeat(th / math.pi + .5, n + 1)], 1); add('M_SphereScreen', N * r + c, quads(m + 1, n + 1), uv, N)
    with use('sphere', 'sphere_base'):
        q = np.array([[cx + 87 * math.cos(a), cy + 87 * math.sin(a)] for a in np.linspace(0, 2 * math.pi, 73)[:-1]])
        loft(TRIM, q, [(0, z - 2), (0, z + 5.5), (1.2, z + 6), (1.2, z + 7.4), (-1, z + 7.6), (-9, z + 8.2)], [(.05, .05, .06)] * 2 + [WHITE] * 3); band(q, z + 5.7, .25, 'violet', .11, 1.25)
        wall('M_Fac_shops', q, z, z + 4.6, 5., 5., (16, 4), rows=2); cap(TRIM, Polygon(offset(q, -9)), z + 8.2, (.2, .2, .22))
        for a in np.linspace(0, 2 * math.pi, 25)[:-1]: lamp(cx + 97 * math.cos(a), cy + 97 * math.sin(a), z + 9, (.62, .08, 1.), 34, 4)
material('M_SphereScreen', emissive=(.10, .16, .5), strength=1.5, base=(.01, .01, .012), rough=.5, bake=False, vcol=False)

# ------------------------------------------------------------------ Wynn, Encore, Fashion Show, Treasure Island
@hero('w205501268', 'w27910891', 'w135291730', 'w111322055', 'w111413431')
def wynn():
    for k, H, s in (('w205501268', 187, 'Wynn'), ('w27910891', 192, 'Encore')):
        r = R(k, .4)
        with at(*r.mean(0)):
            _, z0, z1 = tower(r, H, 'bronze', 4.5, 4.05, tint((1, .62, .32), .10, 60, .2, .4), crown=((0, 0), (.6, 0), (.6, 3), (-.6, 3.4), (-2.5, 9), (-3, 9)), trim=(.16, .09, .05), seed=3); band(r, z1 + .4, .5, 'amber', .06, .7)
            for d in ((-.95, .3), (.2, -1), (.9, .1), (0, 1)): pl, L = onwall(r, d, z1 - 17, out=.5); letters(pl, s, 'savoye', 9.5 if L > 30 else 7, 'white', .36, .4)
    with at(-100, 2240): [podium(k, 14, col=(.45, .30, .20), glow=tint((1, .6, .3), .10)) for k in ('w135291730', 'w111322055', 'w111413431')]

@hero('w180584255', 'w180584270')
def fashion():
    with at(-500, 1950):
        podium('w180584255', 19, col=(.55, .55, .56), glow=tint((.8, .85, 1), .05), seed=4)
        c = np.array([-421., 1935.]); a = np.linspace(0, 2 * math.pi, 49)[:-1]; ya = math.atan2(130, 63); e = np.stack([73 * np.cos(a), 24 * np.sin(a)], 1) @ np.array([[math.cos(ya), math.sin(ya)], [-math.sin(ya), math.cos(ya)]]) + c; z = gz(*c) + 34
        loft(TRIM, e, [(-6, z - .5), (0, z + 1.5), (0, z + 3), (-5, z + 5)], (.55, .55, .58), glow=K((.45, .5, .9), .16)); cap(TRIM, Polygon(offset(e, -6)), z - .5, (.55, .55, .58), down=True, glow=K((.45, .3, .9), .13)); cap(TRIM, Polygon(offset(e, -5)), z + 5, (.5, .5, .5)); band(e, z + 1.9, .5, 'violet', .2, .1)
        for t in (-.5, .5): p = c + np.array([math.cos(ya), math.sin(ya)]) * 73 * t; lathe(TRIM, (*p, gz(*p)), [(3.2, 0), (1.8, 12), (2.4, 34)], 12, WHITE, glow=K((.5, .4, 1), .10))
        r = R('w180584255', 2)
        for t, n in ((.25, 'fashion'), (.6, 'gp_wide'), (.85, 'abstract_a')): pl, L = onwall(r, (.9, -.45), gz(-460, 1900) + 13, t, 1.); screen(pl, 22, 9, n)

@hero('w27727145', 'w33959894', 'w33992535', 'w111367820', 'w403004627')
def treasure_island():
    r = R('w27727145', .8); z = gz(*r.mean(0))
    with at(-680, 1680):
        _, z0, z1 = tower(r, 106, 'ti', 4.1, 2.95, tint((1, .56, .26), .15, 30, .6, .24), crown=((0, -3), (.8, -2.6), (.8, -1.2), (0, -1), (0, 2), (1.4, 3), (1.4, 5.5), (0, 6)), trim=(.7, .6, .45), cglow=K(OLIVE, .24), top=(4, 5, (.35, .2, .13)), z0=z, seed=2); band(r, z1 - 2, .35, 'gold', .11, 1.)
        for d in ((1, -.1), (-.6, -.8), (.55, .85), (-.4, .9)): pl, L = onwall(r, d, z1 + 1.2, out=1.6); letters(pl, 'TREASURE ISLAND', 'copperb', min(4.2, L * .052), 'gold', .2, .5)
        podium('w33959894', 13, col=(.62, .40, .27), glow=tint((1, .56, .26), .14, 9, .2, .15), seed=2)
        pl = Plane((-540, 1604, gz(-540, 1604) + 17), (.35, .94, 0))
        for p2 in (pl, Plane(pl.o - pl.n * 2.4, -pl.r)): screen(p2, 15, 22, 'ti', y=2); letters(p2, 'TI', 'copperb', 6.5, 'red', .36, .8, 1.4, y=14.6)
        box(TRIM, (-540, 1604, gz(-540, 1604) - 1), (6, 3, 8), math.atan2(.94, .35), DARK)
        podium('w33992535', 12, shop=False, far='M_Fac_garage', seed=1); podium('w111367820', 14, shop=False, far='M_Fac_garage'); podium('w403004627', 14, shop=False, far='M_Fac_garage')

# ------------------------------------------------------------------ Venetian, Palazzo
@hero('w30424125', 'w180584269', 'r7770314', 'w30618090', 'w111322067', 'w43875964', 'w111367819', 'w180584267')
def venetian():
    cr = ((0, -9), (.9, -8.6), (.9, -7.6), (0, -7.4), (0, -1), (1.8, 0), (1.8, 2.2), (0, 2.6), (0, 4.5))
    with at(-330, 1640):
        r = R('w30424125', .8); _, z0, z1 = tower(r, 186, 'palazzo', 4.4, 3.5, tint(OLIVE, .13, 26, .5, .16), crown=cr, cglow=K(OLIVE, .26), trim=(.72, .60, .42), top=(5, 6, (.5, .4, .28)), seed=5); band(r, z1 - 7.9, .55, 'gold', .6, 1.); band(r, z1 + .3, .6, 'gold', .6, 1.9); piers(r, z0, z1, 8.8)
        for d in ((-.86, .5), (.05, 1), (1, 0), (-.6, -.8)):
            pl, L = onwall(r, d, z1 - 20, out=.6, minL=8)
            for i, ch in enumerate('PALAZZO'): letters(pl, ch, 'copperb', 6.2, 'gold', .3, .5, y=-i * 9.6)
    with at(-380, 1600): podium('w180584269', 25, col=(.62, .50, .34), glow=tint(OLIVE, .13, 10, .2, .15), seed=6)
    for k, H, s in (('w30618090', 137, 7), ('w111322067', 92, 9)):
        r = R(k, .8)
        with at(*r.mean(0)):
            _, z0, z1 = tower(r, H, 'venetian', 4.2, 3.6, tint(OLIVE, .08, 26, .8, .22), crown=cr, cglow=K(OLIVE, .30), trim=(.72, .62, .46), top=(4, 5, (.4, .33, .24)), seed=s); band(r, z1 - 7.9, .5, 'gold', .36, 1.); band(r, z1 + .3, .55, 'gold', .6, 1.9); piers(r, z0, z1, 12.6)
            for d in (((-1, 0), (0, 1), (0, -1)) if s == 7 else ((-1, 0), (0, -1))): pl, L = onwall(r, d, z1 + 2.8, out=1.9, minL=10); letters(pl, 'VENETIAN', 'copperb', min(6., L * .1), 'gold', .36, .6)
    with at(-560, 1390):
        podium('r7770314', 17, col=(.60, .50, .36), glow=tint(OLIVE, .13, 9, .2, .15), seed=11)
        doge(); campanile()
        z = gz(-585, 1405); W = (.80, .74, .66)                       # Rialto bridge and the boulevard LED sign
        for i in range(12): a, b = i / 12, (i + 1) / 12; f = lambda t: z + 1 + 5.5 * math.sin(math.pi * t); beam(TRIM, (-598 + 26 * a, 1409, f(a)), (-598 + 26 * b, 1409, f(b)), 9, .8, W, glow=GOLD * .16)
        for x in np.linspace(-592, -580, 5): box(TRIM, (x, 1409, z + 6), (2.0, 8, 3.4), 0, W, glow=GOLD * .22)
        s = Plane((-590, 1478, gz(-590, 1478) + 17), (-.9, .43, 0))
        for q in (s, Plane(s.o - s.n * 3, -s.r)): screen(q, 14, 25, 'venetian'); letters(q, 'VENETIAN', 'copperb', 2.1, 'gold', .3, .4, 1.3, y=13.6)
        box(TRIM, (-589, 1477, gz(-590, 1478) - 1), (8, 4, 6), 2.7, (.4, .33, .24))
    with at(-150, 1300):
        podium('w111367819', 21, col=(.52, .42, .30), glow=gold(.06, 12), shop=False, seed=5); r = R('w111367819', 2)
        for x, y, d in ((-60, 1412, (.18, 1)), (-215, 1530, (.86, .5))): d = np.array(d) / np.hypot(*d); pl = Plane((x, y, gz(x, y) + 24), (-d[1], d[0], 0)); letters(pl, 'THE VENETIAN EXPO', 'copperb', 3.6, 'orange', .3, .5); rail(pl, 62, 0, 9, 3)
        for k in range(5): p, L = onwall(r, (.75, .6), gz(-215, 1520) + 12, .12 + k * .17, .5); [flat(NEON, p, shapely.box(x - .5, -7, x + .5, 7), 0, .2, U('magenta', .3)) for x in (-6, 6)]; lamp(*p.at(0, 0, 4), atlas.NEON['magenta'], 60, 6)
def doge():
    """Doge's Palace front on the lagoon."""
    z = gz(-585, 1405); pl = Plane((-560.5, 1405, z), (0, -1, 0)); w = 66; g = lambda s: K(GOLD * np.array([1, 1.15, 1.5]), s); W = (.80, .74, .66)
    flat(TRIM, pl, shapely.box(-w / 2, 0, w / 2, 25), .1, -2, col=(.3, .22, .14)); arcade(pl, w, 7.2, 17, 0, pier=.24, col=W, glow=g(.32), blevel=.06, pointed=True); arcade(pl, w, 6.2, 34, 7.2, pier=.22, col=W, glow=g(.36), blevel=.06, pointed=True)
    wn = unary_union([shapely.box(x - 1.4, 16, x + 1.4, 20.2).union(Point(x, 20.2).buffer(1.4)) for x in np.linspace(-w / 2 + 6, w / 2 - 6, 7)]); up = shapely.box(-w / 2, 13.4, w / 2, 23.5).difference(wn); flat(TRIM, pl, up, .8, 0, col=(.78, .60, .50), side=(TRIM, (0, 0), W), glow=g(.26)); flat(NEON, pl, wn, 0, -.4, U('gold', .11))
    dia = [Polygon([(x - .75, y), (x, y - .75), (x + .75, y), (x, y + .75)]) for x in np.arange(-w / 2 + 1, w / 2, 1.9) for y in (14.6, 21.9)]; flat(TRIM, pl, unary_union(dia).difference(wn), 0, .83, col=(.5, .25, .2), glow=g(.26))
    flat(TRIM, pl, unary_union([Polygon([(x - .7, 23.5), (x + .7, 23.5), (x + .35, 25), (x, 25.8), (x - .35, 25)]) for x in np.arange(-w / 2 + 1, w / 2, 2.1)]), .5, .1, col=W, side=(TRIM, (0, 0), W), glow=g(.3))
def campanile():
    c = R('w43875964', .3); m = c.mean(0); z = gz(*m); B, W = (.34, .20, .13), (.80, .74, .66); yaw = math.atan2(*(c[1] - c[0])[::-1]); sq = lambda s: rect(*m, s, s, yaw); q = sq(12.6)
    loft(TRIM, q, [(0, z - 2)] + [(0, z + h) for h in (0, 5, 12, 22, 36, 58)], B, glow=tint((1, .64, .32), .36, 13, .10, .16))
    for k in range(4):
        p2, L = on_edge(q[k], q[(k + 1) % 4], z + 6, .5, .05)
        for x in (-4.4, -2.2, 0, 2.2, 4.4):
            for y0, y1 in ((0, 8), (8, 20), (20, 50)): flat(TRIM, p2, shapely.box(x - .35, y0, x + .35, y1), .35, 0, col=(.45, .27, .18), side=(TRIM, (0, 0), B), glow=K((1, .64, .32), .40 * (.18 + .82 * math.exp(-(y0 + 8) / 14))))
        p3, L = on_edge(q[k], q[(k + 1) % 4], z + 61, .5, -.3); arcade(p3, 11.4, 8.5, 4, 0, pier=.26, col=W, glow=K(OLIVE, .42), back='gold', blevel=.11)
    loft(TRIM, q, [(0, z + 58), (1.1, z + 59), (1.1, z + 60.4), (0, z + 61)], W, glow=K(OLIVE, .36), close_top=True); loft(TRIM, q, [(0, z + 69.5), (1, z + 70.2), (1, z + 71.2), (-.6, z + 71.6), (-.6, z + 77.5), (.2, z + 78), (.2, z + 78.8), (-.6, z + 79)], W, glow=K(OLIVE, .32))
    loft(TRIM, sq(11.4), [(0, z + 79), (-5.6, z + 93)], (.22, .32, .27), glow=K((.8, .9, .7), .10)); lathe(TRIM, (*m, z + 92.5), [(.8, 0), (.3, 1), (.9, 2.2), (.2, 3.6)], 8, (.8, .6, .2), glow=K(GOLD, .9))
    for q in sq(20): lamp(*q, z + 3, GOLD, 60, 3)

# ------------------------------------------------------------------ Hard Rock site
@hero('w1468774558', 'w27727143', 'w33957359', 'w33957718')
def hard_rock():
    c = np.array([-779.5, 1284.5]); z = gz(-760, 1284)
    # guitar outline (half widths in m, scaled from photos of October 2026): lower bout, waist, upper bout with two horns
    LB = [(-26, 0), (-38, 8), (-46.5, 24), (-48.2, 44), (-44.5, 66), (-36, 86), (-30.5, 100), (-30.5, 114), (-34.5, 132), (-36.5, 148), (-34, 164), (-28, 174), (-22, 176), (-17.5, 170), (-14.5, 159), (-9, 151)]
    RB = [(9, 146), (13, 147), (17, 154), (22.5, 163), (28, 165), (31.5, 158), (33, 146), (31.5, 128), (28.8, 112), (30.5, 98), (38, 82), (45, 62), (48.2, 42), (46, 22), (38, 8), (26, 0)]
    def smooth(P, n=5):
        P = np.concatenate([np.stack([np.interp(np.linspace(i, i + 1, n + 1)[:-1], range(len(P)), np.array(P, float)[:, k]) for k in (0, 1)], 1) for i in range(len(P) - 1)] + [np.array(P[-1:], float)])
        for _ in range(12): P[1:-1] = P[1:-1] * .5 + (P[:-2] + P[2:]) * .25
        return P
    out = np.concatenate([smooth(LB), smooth(RB)]); body = Polygon(out).buffer(0); neck = shapely.box(-7, 30, 7, 152); bulge = lambda x: 9.5 + 3. * (1 - (x / 49) ** 2)
    lines = unary_union([Polygon([(-60, -5), (-8, -5), (-17, 30), (-29, 62), (-34, 100), (-60, 110)]), Polygon([(60, 178), (60, 100), (30, 96), (24, 120), (10, 146), (10, 178)]), Point(0, 62).buffer(31)])
    with at(-790, 1280):
        for s in (1, -1):
            for mat, reg in (('M_Fac_guitar_lines', body.intersection(lines).difference(neck)), ('M_Fac_guitar_plain', body.difference(lines).difference(neck))):
                for x0 in np.arange(-50, 50, 6.):
                    v, t = triangulate(reg.intersection(shapely.box(x0, -5, x0 + 6, 200)))
                    if len(v): X = v[:, 0]; P = np.stack([c[0] + X, c[1] + s * bulge(X), z + v[:, 1]], 1); add(mat, P, t if s < 0 else t[:, ::-1], np.stack([X / 3.6 / 16, v[:, 1] / 4.3 / 16], 1), (0, s, 0), (1, 1, 1), np.full((len(v), 3), .05))
            pl = Plane((c[0], c[1] + s * 12.3, z), (-s, 0, 0)); flat(TRIM, pl, neck, .5, 0, col=(.03, .035, .05), side=(TRIM, (0, 0), DARK))
            for x in np.linspace(-5.4, 5.4, 6): flat(TRIM, pl, shapely.box(x - .28, 31, x + .28, 158), .9, .5, col=(.35, .37, .42), side=(TRIM, (0, 0), DARK))
            tube(TRIM, [[c[0] + x, c[1] + s * (bulge(x) + .3), z + h] for x, h in out], .55, 5, WHITE, glow=(.06, .06, .07))
        n = len(out); P = np.array([[c[0] + x, c[1] + s * bulge(x), z + h] for s in (-1, 1) for x, h in out]); i = np.arange(n - 1); f = np.concatenate([np.stack([i, i + n, i + 1 + n], 1), np.stack([i, i + 1 + n, i + 1], 1)]); add(TRIM, P, f, None, None, (.03, .06, .14))
        # unfinished neck: concrete core, steel frame, work platforms
        box(TRIM, (c[0] + 1, c[1], z + 150), (10, 14, 26), 0, (.45, .45, .44))
        for x in (-9, -5, 3, 9):
            for y in (-7, 7): beam(TRIM, (c[0] + x, c[1] + y, z + 150), (c[0] + x, c[1] + y, z + 201 - abs(x)), .8, col=(.10, .07, .06))
        for h in range(158, 200, 7):
            for a, b in (((-9, -7), (9, -7)), ((-9, 7), (9, 7)), ((-9, -7), (-9, 7)), ((9, -7), (9, 7))): beam(TRIM, (c[0] + a[0], c[1] + a[1], z + h), (c[0] + b[0], c[1] + b[1], z + h), .5, col=(.12, .07, .05))
        for h, x in ((176, -6), (190, 4)): box(TRIM, (c[0] + x, c[1], z + h), (9, 17, .5), 0, (.45, .07, .03))
        for x, h in ((-6, 178), (6, 171), (0, 192)):
            for y in (-7.6, 7.6): box(NEON, (c[0] + x, c[1] + y, z + h), (.8, .3, .4), 0, uv=U('white', .6))
            lamp(c[0] + x, c[1], z + h + 2, (1, .95, .85), 50, 3)
        # tower crane beside the tower
        k = np.array([c[0] - 44, c[1] + 24]); zt = z + 232; red, wh = (.55, .05, .03), (.6, .6, .6)
        for i in range(29):
            h = z + 8 * i; co = red if i % 6 < 3 else wh
            for a in (-1, 1):
                for b in (-1, 1): beam(TRIM, (k[0] + a, k[1] + b, h), (k[0] + a, k[1] + b, h + 8), .28, col=co)
                beam(TRIM, (k[0] - a, k[1] + a, h), (k[0] + a, k[1] + a, h + 8), .18, col=co)
        for i in range(-3, 9):
            x = k[0] + i * 8; co = red if i % 2 else wh; beam(TRIM, (x, k[1], zt + 1.8), (x + 8, k[1], zt + 1.8), .25, col=co)
            for b in (-.8, .8): beam(TRIM, (x, k[1] + b, zt), (x + 8, k[1] + b, zt), .25, col=co); beam(TRIM, (x, k[1] + b, zt), (x + 4, k[1], zt + 1.8), .15, col=co); beam(TRIM, (x + 4, k[1], zt + 1.8), (x + 8, k[1] + b, zt), .15, col=co)
        for p in ((k[0], k[1], zt + 4), (k[0] + 72, k[1], zt + 1.5), (k[0] - 24, k[1], zt + 1.5)): box('M_Neon_Flicker', p, (.9, .9, .9), 0, uv=U('red', 1.))
        for x, y in ((-800, 1330), (-840, 1260), (-760, 1230)): zz = gz(x, y); beam(TRIM, (x, y, zz), (x, y, zz + 14), .2, col=WHITE); box(NEON, (x, y, zz + 14), (2.2, .4, .8), .6, uv=U('white', .6)); lamp(x, y, zz + 16, (1, .95, .85), 380, 3)
    with at(-990, 1290):
        r = R('w27727143', .8); z = gz(-960, 1290); _, z0, z1 = tower(r, 66, 'mirage', 4., 3.1, z0=z, crown=None, roof=False, seed=4); wall('M_Fac_shell', r, z1, z1 + 28, 4., 3.1, seed=2); loft(TRIM, r, [(0, z1 + 28), (.7, z1 + 28), (.7, z1 + 36), (0, z1 + 36)], WHITE, glow=K((.8, .85, 1), .02)); cap('M_Roof', Polygon(r), z1 + 34, (.5, .5, .5)); nr, L = outward(r)
        for k in np.where(L < 16)[0]: loft(TRIM, r[[k, (k + 1) % len(r)]], [(.6, z - 2), (.6, z1 + 30)], (.62, .62, .62), closed=False, glow=K((.8, .85, 1), .015))
    with at(-1000, 1350): podium('w33957359', 11, col=(.6, .57, .5), shop=False, seed=3); podium('w33957718', 13, shop=False, far='M_Fac_garage', seed=3)
