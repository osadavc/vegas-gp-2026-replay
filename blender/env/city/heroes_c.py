"""Landmarks, part 2: Caesars Palace, High Roller, LINQ, Harrah's, Casino Royale, Flamingo, Vanderpump, Horseshoe."""
from parts import *

@hero('w115672893', 'w134949102', 'w134944648', 'w134949402', 'w134949098', 'w134949101', 'w126267789', 'w1176928048', 'w34068416')
def caesars():
    gl = tint((.9, .85, .8), .115, 25, 0, .45); ylw = GOLD * np.array([1, 1.25, 1.])
    cr = ((0, 0), (.9, .4), (.9, 1.2), (.1, 1.4), (.1, 4.4), (1.5, 5), (1.5, 6), (0, 6.4), (0, 12), (1.6, 13), (1.6, 14.4), (0, 14.8)); W = (.74, .66, .50)
    for k, H, dirs, seed in (('w134944648', 133, ((0, -1), (0, 1)), 1), ('w126267789', 107, ((0, -1), (0, 1)), 4), ('w1176928048', 111, ((0, 1), (0, -1)), 6), ('w134949102', 71, (), 2), ('w134949098', 52, (), 3), ('w134949101', 45, (), 5), ('w134949402', 40, (), 7)):
        r = R(k, .8)
        with at(*r.mean(0)):
            big = H > 100; _, z0, z1 = tower(r, H - (15 if big else 3), 'caesars', 4.6, 3.55, gl, crown=cr if big else ((0, 0), (.8, .3), (.8, 2), (0, 2.4)), trim=W, cglow=K(ylw, .17) if big else gl, top=(4, 3, (.4, .36, .3)), seed=seed)
            if not big: continue
            band(r, z1 + 1.8, .3, 'gold', .3, 1.); band(r, z1 + 5.4, .3, 'gold', .3, 1.6); band(r, z1 + 13.4, .35, 'gold', .3, 1.7); n, L = outward(r)
            for d in dirs:
                ks = sorted([q for q in range(len(r)) if n[q] @ np.array(d) > .9 and L[q] > 14], key=lambda q: -L[q])[:3]
                for q in ks: pl, l = on_edge(r[q], r[(q + 1) % len(r)], z1 + 14.6, .5, 1.2); w = min(l * .8, 34); gable(pl, w, w * .24, 0, W, 2., K(ylw, .11), -1); flat(TRIM, pl, Polygon([(-w * .4, w * .02), (w * .4, w * .02), (0, w * .2)]), 0, 1.1, col=W, glow=K(ylw, .30))
            pl, l = onwall(r, (1, 0), z1 + 8.2, out=.7, minL=5); letters(pl, 'CAESARS PALACE', 'papyrus', min(1.8, l * .07), 'red', .6, .3)
    with at(-900, 760):
        podium('w115672893', 12, col=(.70, .65, .55), glow=tint(WARMW, .16, 12), cut=osm_poly('w34068416'), seed=8); S = (.75, .7, .6)
        pl = Plane((-897, 728, gz(-890, 728)), (0, 1, 0)); columns(pl, np.linspace(-26, 26, 14), 11, .75, 0, 3, S, K(WARMW, .34)); flat(TRIM, pl, shapely.box(-28, 11, 28, 14), 4, 0, col=S, side=(TRIM, (0, 0), (.6, .55, .45)), glow=K(WARMW, .26)); gable(pl, 58, 6, 14, S, 4, K(WARMW, .24)); letters(pl, 'CAESARS PALACE', 'papyrus', 1.8, 'red', .5, .3, 4.1, y=11.6)
        colosseum()
    with at(-850, 1050): forum_shops()
    with at(-800, 630):                       # new marquee, 210 ft x 62 ft, two sided, round medallion on top
        x, y = -801., 628.; z = gz(x, y); C = (.72, .72, .72)
        for s in (1, -1):
            pl = Plane((x, y + s * 2.6, z), (-s, 0, 0)); screen(pl, 16.4, 44, 'luxe', y=31, depth=.8, col=C, frame=1.2)
            for y0, y1, dp in ((0, 8, .8), (53.6, 58, 1.2)): flat(TRIM, pl, shapely.box(-9.45, y0, 9.45, y1), dp, 0, col=C, side=(TRIM, (0, 0), C))
            letters(pl, 'CAESARS PALACE', 'papyrus', 1.75, 'red', .6, .4, 1.2, y=54.8); gable(pl, 20.5, 4.6, 58, C, 1.4); flat(NEON, pl, Point(0, 61.5).buffer(2.9, 16), .6, 1., U('white', .3), side=(TRIM, (0, 0), C))
            p2 = Plane((x + s * 9.45, y, z), (0, s, 0)); flat(NEON, p2, shapely.box(-1.2, 9, 1.2, 53), 0, .1, U('ice', .2))
        box(TRIM, (x, y, z - 1), (18.9, 5.2, 59), 0, C)
def colosseum():
    c = (-945., 921.); z = gz(-905, 915); rng = range(44)
    lathe(TRIM, (*c, z), [(38, -2), (38, 6), (38.8, 6.4), (38.8, 7.4), (38, 7.8), (38, 13), (38, 19), (38, 26), (39.4, 27), (39.4, 28.6), (38, 29), (38, 33), (39, 33.6), (39, 34.6), (37, 35)], 64, (.70, .56, .36), glow=lambda h, H: (np.where(h < 26, .10 + .36 * np.exp(-np.abs(h - 8) / 9), .30))[:, None] * GOLD); lathe('M_Dark', (*c, z), [(37, 35), (20, 40), (0, 42)], 48, (.10, .09, .08))
    for i in rng:
        a = 2 * math.pi * i / 44; pl = Plane((c[0] + 38.05 * math.cos(a), c[1] + 38.05 * math.sin(a), z), (-math.sin(a), math.cos(a), 0)); w = 1.35
        flat(TRIM, pl, Polygon([(-w, 8.6), (w, 8.6)] + [(w * math.cos(t), 21 + w * math.sin(t)) for t in np.linspace(0, math.pi, 7)]), 0, .05, col=(.05, .035, .02), glow=K(GOLD, .25)); flat(NEON, pl, shapely.box(-w, 8.4, w, 8.9), 0, .12, U('gold', .06)); columns(pl, (2.7,), 17.6, .55, 8, .4, (.74, .6, .4), lambda h, H: (.12 + .5 * np.exp(-h / 7))[:, None] * GOLD, 6)
    ring = np.array([[c[0] + 39.5 * math.cos(a), c[1] + 39.5 * math.sin(a)] for a in np.linspace(0, 2 * math.pi, 65)[:-1]]); band(ring, z + 29.2, .3, 'amber', .3, .1); band(ring, z + 7.6, .25, 'gold', .2, .1)
    letters(Plane((c[0] + 31.2, c[1] + 23.4, z + 30.2), (-.6, .8, 0)), 'COLOSSEUM', 'papyrus', 2., 'gold', .3, .3, 1.)
def forum_shops():
    podium('w34068416', 19, col=(.66, .56, .42), glow=gold(.22, 14, .5), seed=13); r = ccw(osm_poly('w34068416').difference(CORRIDOR.buffer(1)), 2.); n, L = outward(r); m = (r + np.roll(r, -1, 0)) / 2; d, _, w, _ = track(m[:, 0], m[:, 1]); S = (.75, .66, .5)
    for k in range(len(r)):
        if L[k] > 9 and d[k] - w[k] < 70 and n[k][0] > .1:
            pl, l = on_edge(r[k], r[(k + 1) % len(r)], gz(*m[k]), .5, .3); columns(pl, np.linspace(-l / 2 + 1, l / 2 - 1, max(2, int(l / 6))), 12, .7, 5.4, 1., S, gold(.42, 6), 8); flat(TRIM, pl, shapely.box(-l / 2, 17.4, l / 2, 20.4), 2., 0, col=S, side=(TRIM, (0, 0), CREAM), glow=K(GOLD, .32)); band(np.array([r[k], r[(k + 1) % len(r)]]), gz(*m[k]) + 17.1, .22, 'gold', .2, 2.4, closed=False)
    pl, l = onwall(r, (1, -.15), gz(-775, 1010) + 21.5, .5, 1.5); letters(pl, 'THE FORUM SHOPS', 'papyrus', 2.6, 'warm', .3, .4)
    for x, y, h in ((-776, 1003, 16), (-772, 1062, 16)):
        if CORRIDOR.buffer(12).contains(Point(x, y)): continue
        z = gz(x, y); lathe(TRIM, (x, y, z), [(9, 0), (9, h), (10, h + 1), (10, h + 3), (8, h + 3.4), (6, h + 7), (0, h + 9)], 24, (.70, .6, .45), glow=gold(.45, 9, .4)); [lathe(TRIM, (x + 9.6 * math.cos(a), y + 9.6 * math.sin(a), z), [(.8, 0), (.55, 1), (.5, h - 1), (.8, h)], 6, S, glow=gold(.5, 7)) for a in np.linspace(0, 2 * math.pi, 13)[:-1]]
    x, y = -812., 941.; z = gz(x, y); C = (.70, .62, .5)       # older pillar sign with two columns
    for s in (1, -1):
        pl = Plane((x, y + s * 2.4, z), (-s, 0, 0)); flat(TRIM, pl, shapely.box(-9, 0, 9, 40), .4, 0, col=C, glow=K(WARMW, .14), side=(TRIM, (0, 0), C)); columns(pl, (-8, 8), 34, 1., 2, 1., C, gold(.3, 14)); flat(TRIM, pl, shapely.box(-10.5, 38, 10.5, 41), 1.6, 0, col=C, side=(TRIM, (0, 0), C), glow=K(WARMW, .16)); gable(pl, 21, 4, 41, C, 1.6, K(WARMW, .12))
        letters(pl, 'CAESARS', 'papyrus', 3.3, 'red', .6, .6, .5, y=32.5); letters(pl, 'PALACE', 'papyrus', 3.3, 'red', .6, .6, .5, y=27.4); screen(pl, 13, 9.5, 'caesars_small', y=20); flat(TRIM, pl, shapely.box(-6.8, 6.2, 6.8, 13.8), 1.5, 0, col=(.012, .02, .016), side=(TRIM, (0, 0), C)); letters(pl, 'NOBU HOTEL', 'futura', 1.1, 'white', .2, .1, 1.6, y=9.6)
    box(TRIM, (x, y, z - 1), (18, 4.8, 41), 0, C)

@hero()
def omnia():
    """Hell's Kitchen and the round fountain court at the north-west corner of Flamingo Road."""
    with at(-800, 684):
        for key in ('w34000287',):
            used(key); podium(key, 11, col=(.05, .04, .04), seed=2); r = R(key, .8); z = gz(-795, 684)
            for d, w in (((1, 0), 26), ((0, 1), 16)):
                pl, L = onwall(r, d, z + 8.5, .5, .5); screen(pl, min(w, L * .8), 5.5, 'hells')
                for i, x in enumerate(np.linspace(-L * .42, L * .42, max(2, int(L / 2.2)))): flat('M_Neon_Flicker', pl, Polygon([(x - .8, 3.6), (x + .8, 3.6), (x + .3, 6 + (i % 3)), (x, 7.4 + (i * 7 % 4))]), .0, 1., U('orange', .36))
        for a in np.arange(0, 2 * math.pi, .7): lamp(-820 + 26 * math.cos(a), 728 + 7 * math.sin(a), gz(-820, 728) + .6, (.6, .9, 1), 14, 2)
        z = gz(-860, 636); lathe(TRIM, (-860, 636, z), [(15.5, 0), (15.5, 5), (14, 6.4), (3, 12), (0, 14)], 24, (.55, .10, .08), glow=K(WARMW, .16)); lathe(NEON, (-860, 636, z + 5), [(15.8, 0), (15.8, .3)], 24, uv=U('warm', .3)); letters(Plane((-845, 620, z + 9), (.8, .6, 0)), 'ABSINTHE', 'didotb', 2.2, 'green', .36, .3)

# ------------------------------------------------------------------ High Roller, LINQ, Harrah's, Casino Royale
@hero()
def high_roller():
    x, y = -342., 905.; z = gz(x, y); c = (x, y, z + 88.3); R0, n = 76.5, 28; NODES['highroller_wheel'] = dict(t=c, chunk='hero', extras=dict(axis=[1, 0, 0], radius=79.2, pods=28)); W = (.62, .62, .64); lo = (.10, .10, .13)
    with use('hero', 'highroller_wheel'):
        a = np.linspace(0, 2 * math.pi, 113)[:-1]; ring = lambda r, dx: np.stack([np.full(len(a), c[0] + dx), c[1] + r * np.cos(a), c[2] + r * np.sin(a)], 1)
        tube(TRIM, ring(R0, 0), 1.0, 8, W, glow=lo, closed=True)
        for dx in (-1.6, 1.6): tube(NEON, ring(R0 - .9, dx * .75), .20, 4, uv=U('white', .2), closed=True)
        for i in range(n):
            t = 2 * math.pi * i / n; rim = np.array([c[0], c[1] + R0 * math.cos(t), c[2] + R0 * math.sin(t)])
            for dx in (-5.2, 5.2): beam(TRIM, (c[0] + dx, c[1], c[2]), rim, .10, col=(.4, .4, .42), glow=(.05, .05, .07))
            p = np.array([c[0], c[1] + (R0 + 4.1) * math.cos(t), c[2] + (R0 + 4.1) * math.sin(t)]); th = np.linspace(-math.pi / 2, math.pi / 2, 7); lathe(TRIM, p, [(2.9 * math.cos(b), 2.9 * math.sin(b)) for b in th], 12, (.10, .11, .13), glow=(.05, .06, .09)); lathe(NEON, p, [(2.95, -.5), (2.95, -.1)], 12, uv=U('ice', .11)); lathe(NEON, p, [(1.8, -2.2), (2.3, -1.9)], 12, uv=U('white', .2))
        tube(TRIM, [(c[0] - 6.5, c[1], c[2]), (c[0] + 6.5, c[1], c[2])], 2.1, 12, W, glow=lo)
    with at(-300, 905):
        for s in (-1, 1):
            for dy in (-31, 31): tube(TRIM, [(x + s * 12, y + dy, z - 1), (x + s * 7.5, y, c[2])], 1.35, 10, W, glow=lo)
        tube(TRIM, [(x + 72, y, z - 1), (x + 9, y, c[2] - 1)], 1.5, 10, W, glow=lo); box(TRIM, (x, y, z), (30, 60, 9), 0, (.35, .35, .37))
        for dy in (-26, -13, 0, 13, 26): [lamp(x + s * 18, y + dy, z + 12, (.7, .3, 1.), 160, 5) for s in (1, -1)]

@hero('w115771295', 'w115773426', 'w115771879', 'w402543936', 'w402543935', 'w310585854')
def linq():
    pur = tint(PURPLE, .11, 22, .1, .2)
    with at(-600, 970):
        r = R('w115773426', .8); _, z0, z1 = tower(r, 57, 'linq', 4.1, 2.85, tint((.55, .4, 1), .07, 40), seed=1); band(r, z1 + .2, .3, 'violet', .3, .6)
        for d in ((-1, 0), (0, 1), (1, 0)): pl, L = onwall(r, d, z1 - 8, out=.6); letters(pl, 'THE LINQ', 'futura', min(5, L * .1), 'white', .3, .5)
        podium('w115771295', 14, col=(.30, .30, .33), glow=pur, seed=5); podium('w115771879', 17, shop=False, far='M_Fac_garage')
        for k in ('w402543936', 'w402543935', 'w310585854'): podium(k, 9, col=(.4, .36, .34), glow=tint(WARMW, .14, 10), seed=9)
        r = R('w115771295', 1.5); pl, L = onwall(r, (-1, .1), gz(-735, 985) + 10.5, .5, .8, 14); letters(pl, 'THE', 'futura', 1.6, 'white', .3, .4, y=4.2); letters(pl, 'LINQ', 'futura', 4.2, 'white', .36, .6); [lamp(*pl.at(a, -5, 9), PURPLE, 260, 6) for a in (-22, 0, 22)]
        x, y = -734., 916.; z = gz(x, y); C = (.2, .2, .22)                 # three sided marquee at the promenade
        for i in range(3): b = math.pi + i * 2 * math.pi / 3; pl = Plane((x + 2.6 * math.cos(b), y + 2.6 * math.sin(b), z), (-math.sin(b), math.cos(b), 0)); screen(pl, 9, 30, 'linq_tall', y=23, col=C); flat(TRIM, pl, shapely.box(-4.9, 0, 4.9, 7.5), .6, 0, col=C, side=(TRIM, (0, 0), C))

@hero('w128622185', 'w128632721', 'w111367828', 'w111367853')
def harrahs():
    with at(-600, 1090):
        for k, H in (('w128632721', 69), ('w111367828', 106)):
            r = R(k, .8); _, z0, z1 = tower(r, H, 'harrahs', 4.1, 3., tint(PURPLE, .08, 40, .6, .4), seed=H, trim=(.5, .45, .42), cglow=K(PURPLE, .14)); band(r, z1 + .3, .35, 'violet', .36, .7)
            for d in ((-1, 0), (0, 1), (0, -1)): pl, L = onwall(r, d, z1 - 7.5, out=.6, minL=11); letters(pl, "Harrah's", 'rounded', min(4.2, L * .15), 'red', .6, .5)
        podium('w111367853', 17, shop=False, far='M_Fac_garage'); podium('w128622185', 14, col=(.50, .44, .40), glow=tint(PURPLE, .18, 30, .5, .35), seed=15); r = R('w128622185', 1.5)
        pl, L = onwall(r, (-1, 0), gz(-722, 1100) + 12, .55, .8, 12); letters(pl, "Harrah's", 'rounded', 4.4, 'red', .6, .8, outline=('gold', .36)); screen(pl, 22, 11, 'harrahs', x=-26, y=1); screen(pl, 16, 11, 'race_fans', x=24, y=1)
        for q in (-32, -16, 0, 16, 32): flat('M_Neon_Chase', pl, shapely.box(q - 6, -4.6, q + 6, -4.2), .1, 1.6, U('gold', .36))
@hero('w181282568')
def casino_royale():
    with at(-660, 1230):
        podium('w181282568', 15, col=(.45, .38, .40), glow=tint((1, .3, .6), .12), seed=3); r = R('w181282568', 1.5); pl, L = onwall(r, (-1, .15), gz(-700, 1230) + 12, .45, .8); letters(pl, 'CASINO ROYALE', 'copperb', 2.6, 'gold', .5, .5, y=3); screen(pl, 13, 9, 'royale', x=-18, y=-1.5); screen(pl, 11, 9, 'exchange', x=20, y=-1.5); letters(pl, 'BEST WESTERN PLUS', 'helv', 1., 'white', .3, .2, y=7.2)
        for q in np.arange(-20, 21, 10): flat('M_Neon_Chase', pl, shapely.box(q - 4.6, 1.6, q + 4.6, 1.95), .1, 1., U('warm', .5))

# ------------------------------------------------------------------ Flamingo, Vanderpump, Horseshoe
def outside_(p):
    p = np.array(p, float)
    while CORRIDOR.buffer(2.5).contains(Point(*p)): p = p + (.5, 0)
    return p
def plume(pl, x, y, r, n=13, spread=1.35, cols=('orange', 'gold', 'orange', 'red')):
    """Neon feather fan of the Flamingo front."""
    for i in range(n):
        a = (i - (n - 1) / 2) / (n - 1) * 2 * spread; l = r * (1 - .35 * abs(a) / spread); t = np.linspace(.12, 1, 6); u = a + .35 * np.sign(a) * t ** 2 * min(1, abs(a)); q = np.stack([x + l * t * np.sin(u), y + l * t * np.cos(u)], 1); wd = .16 + .30 * np.sin(np.pi * t ** .8); n2 = np.stack([np.cos(u), -np.sin(u)], 1); flat('M_Neon_Chase', pl, Polygon(np.concatenate([q + n2 * wd[:, None], (q - n2 * wd[:, None])[::-1]])).buffer(0), 0, .8 + .01 * (i % 3), U(cols[i % len(cols)], .36))
    flat(NEON, pl, Point(x, y + r * .10).buffer(r * .10, 5), 0, .86, U('red', .5)); lamp(*pl.at(x, y + r * .4, 4), (1, .35, .08), 170, 5)
@hero('w116761428', 'w115766957', 'w115766962', 'w115768623', 'w116761035', 'w115768211')
def flamingo():
    pk = tint(PINK, .20, 34, .1, .35); W = (.75, .70, .68); feather = shapely.affinity.translate(shapely.affinity.scale(Point(0, 0).buffer(1, 5), .75, 3.4), 0, 4.2)
    with at(-660, 760):
        for k, dirs in (('w115766957', ((0, 1), (-1, 0), (1, 0))), ('w115766962', ((0, 1), (-1, 0), (0, -1)))):
            r = R(k, .8); n, L = outward(r); ends = [q for q in range(len(r)) if L[q] < 25]; _, z0, z1 = tower(r, 80, 'flamingo', 4.1, 2.9, tint(PINK, .08, 45, .2, .35), seed=2, crown=((0, 0), (.4, 0), (.4, 3), (0, 3)), trim=W, cglow=K(PINK, .12), skip=ends)
            for q in ends: loft(TRIM, r[[q, (q + 1) % len(r)]], [(0, z0 - 2)] + [(0, z0 + h) for h in (0, 6, 14, 26, 42, 60, 83)], W, closed=False, glow=pk)
            for d in dirs:
                pl, l = onwall(r, d, z1 - 10, out=.5); small = l < 26; letters(pl, 'Flamingo', 'snellb', min(5.2, l * .19) if small else 6., 'red', .5, .4, .2, x=0 if small else -l * .3, y=0 if small else 2)
                if small:
                    for j, a in enumerate(range(-80, 81, 16)): flat(NEON, pl, shapely.affinity.translate(shapely.affinity.rotate(feather, a, origin=(0, 0)), 0, -11), 0, .35 + .02 * (j % 2), U('orange' if j % 2 else 'red', .36))
            k0 = edge(r, (-1, 0)); pl, l = on_edge(r[k0], r[(k0 + 1) % len(r)], z1 - 5, .5, .5); [flat(NEON, pl, shapely.box(x - .9, -4.5, x + .9, 3.5), 0, .1, U('white', .11)) for x in np.arange(-l / 2 + 4, l / 2 - 2, 3.6)]
        podium('w115768211', 22, shop=False, far='M_Fac_garage'); podium('w116761035', 21, col=(.55, .45, .45), glow=tint(PINK, .16, 14), seed=3)
        podium('w116761428', 13, col=(.60, .45, .45), glow=tint(PINK, .30, 14), seed=21); r = R('w116761428', 1.5)
        pl, L = onwall(r, (-1, .1), gz(-740, 780) + 9.5, .5, .8, 14); letters(pl, 'Flamingo', 'snellb', 5., 'pink', .5, .8, y=1); [flat('M_Neon_Chase', pl, shapely.box(-L / 2 + i * 3, -3.6, -L / 2 + i * 3 + 1.8, -3.2), .1, .5, U('pink', .5)) for i in range(int(L / 3))]
        fr = np.array([(-739.5, 868), (-741.5, 842), (-741.5, 815), (-740.5, 790), (-740, 765), (-739, 738), (-738, 712), (-737, 690)][::-1])[::-1]; zf = gz(-740, 780)      # red ribbon and three plumes on the roof edge
        fr = np.array([outside_(q) for q in fr]); w = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(fr, axis=0).T))]); t = np.linspace(0, w[-1], 60); P = np.c_[np.interp(t, w, fr[:, 0]), np.interp(t, w, fr[:, 1]), zf + 9.6 + 1.3 * np.sin(t / 9.) + 1.1 * (np.sin(t / 23.) > 0)]
        for dz, co in ((0, 'red'), (-.55, 'red'), (-1.2, 'gold')): tube(NEON, P + (0, 0, dz), .11, 4, uv=U(co, .36))
        box(TRIM, (-733, 779, zf + 7.6), (8, 176, 1.8), 0, (.30, .22, .22)); 
        for y in (848, 780, 712): plume(Plane((-741.5 if y != 712 else -739.5, y, zf + 8.6), (0, -1, 0)), 0, 0, 8.5 if y == 780 else 7.)
        z = gz(-735, 856); screen(Plane((-735, 856, z + 12), (-.35, -.94, 0)), 20, 14, 'flamingo'); screen(Plane((-737, 690, z + 11), (.35, -.94, 0)), 18, 12, 'gp_wide')
        for j in range(3):
            for i in range(9): a = (i - 4) * .22; b = math.pi + (j - 1) * .9; p0 = np.array([-738, 826, z + 5.]); q = np.array([math.cos(b) * math.sin(a), math.sin(b) * math.sin(a), math.cos(a)]) * 13; beam('M_Neon_Chase', p0, p0 + q, .5, .2, uv=U('orange' if i % 2 else 'pink', .5))
        lamp(-742, 826, z + 14, (1, .25, .3), 700, 5)
    with at(-420, 760): tower(R('w115768623', .8), 52, 'condo', 4., 3., tint(PINK, .04), seed=8) if have('w115768623') else None
@hero('w61239326', 'w543423255')
def vanderpump():
    with at(-650, 610):
        r = R('w61239326', .8); _, z0, z1 = tower(r, 40, 'cream', 4.3, 3.5, tint(WARMW, .16, 30, .7, .5), seed=9, trim=(.62, .52, .40), crown=((0, 0), (1, .4), (1, 2.6), (0, 3)), cglow=K(WARMW, .22)); podium(Polygon(offset(r, .3)), 6.4, col=(.6, .5, .4), roofcol=.3, seed=4); podium('w543423255', 8, shop=False, far='M_Fac_garage')
        for d in ((-1, 0), (0, -1), (0, 1)):
            pl, L = onwall(r, d, z1 - 9, out=.6)
            if d[0]: letters(pl, 'THE', 'didotb', 1.3, 'warm', .3, .3, y=5.4); letters(pl, 'VANDERPUMP', 'didotb', 3.1, 'warm', .36, .4); letters(pl, 'HOTEL', 'didotb', 1.6, 'warm', .3, .3, y=-3.4)
            else: letters(pl, 'VANDERPUMP HOTEL', 'didotb', min(3.2, L * .05), 'warm', .36, .4)
            screen(Plane(pl.at(0, 10.4, 0), pl.r), min(L * .8, 36), 2.1, 'vanderpump', cover=False, frame=.15, depth=.4)
        band(r, z0 + 7.2, .25, 'pink', .3, .9)
@hero('w116867081', 'w27897922', 'w27897921', 'w1582510992', 'w1582510990')
def horseshoe():
    with at(-600, 470):
        for k, s in (('w27897922', 3), ('w27897921', 8)):
            r = R(k, .8); _, z0, z1 = tower(r, 74, 'ribs', 4.05, 2.95, tint((.95, .95, 1), .20, 60, .6, .6), seed=s, crown=((0, 0), (0, 1), (-3, 7), (-3.2, 7)), trim=(.05, .06, .09))
            for d in ((-1, 0), (0, 1), (0, -1)): pl, L = onwall(r, d, z1 - 7, out=.5); letters(pl, 'HORSESHOE', 'copperb', min(4.4, L * .09), 'red', .5, .4)
            n, L = outward(r); [flat(NEON, on_edge(r[q], r[(q + 1) % len(r)], z0 + 8, .5, .3)[0], shapely.box(-.25, 0, .25, 60), 0, .3, U('violet', .3)) for q in range(len(r)) if 6 < L[q] < 22]
        podium('w116867081', 14, col=(.42, .36, .32), glow=tint(WARMW, .12, 12), seed=31)
        x, y = -731., 553.; z = gz(x, y); C = (.16, .13, .11)               # LED pylon at the Flamingo Road corner
        for i in range(3):
            b = math.pi * .80 + i * 2 * math.pi / 3; pl = Plane((x + 3.6 * math.cos(b), y + 3.6 * math.sin(b), z), (-math.sin(b), math.cos(b), 0)); screen(pl, 12.2, 36, 'horseshoe', y=29, col=C); letters(pl, 'HORSESHOE', 'copperb', 1.45, 'gold', .5, .5, .8, y=49.2)
            for y0, y1 in ((0, 10.5), (47.5, 52)): flat(TRIM, pl, shapely.box(-6.6, y0, 6.6, y1), .8, 0, col=C, side=(TRIM, (0, 0), C))
        names = ['OLE RED', 'WAHLBURGERS', 'STARBUCKS', "GIORDANO'S", 'GRAND BAZAAR SHOPS', 'SWAROVSKI', 'HAUTE DOGGERY', 'SUNGLASSES']; cols = ['red', 'green', 'green', 'red', 'gold', 'ice', 'orange', 'white']; i = 0
        for key, e in list(WAY.items()):                                      # Grand Bazaar shops in front
            if key[0] != 'w' or 'building' not in e.get('tags', {}) or len(e.get('geometry', ())) < 4: continue
            k = 'w%d' % key[1]; p = osm_poly(k); q = p.centroid
            if p.is_empty or not (-735 < q.x < -625 and 462 < q.y < 552 and p.area < 1500): continue
            used(k); h = 7 + i % 3; podium(k, h, col=(.4, .3, .25), glow=tint(WARMW, .3, 6), seed=i, sh=4.4); rr = ccw(p, 1.); z = gz(q.x, q.y); pl, L = onwall(rr, (-1, .1), z + 6, .5, .5); letters(pl, names[i % 8], 'futura', min(1.4, L * .07), cols[i % 8], .5, .3); band(rr, z + h + .6, .12, 'warm', .36, .8); i += 1
