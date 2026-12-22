"""Landmarks, part 3: Paris, Planet Hollywood, Elara, Harmon Corner, BLVD, Bellagio with the lake, Cosmopolitan, CityCenter, Park MGM, MGM Grand, ballpark."""
from parts import *

# ------------------------------------------------------------------ Paris
@hero('w33974140', 'w27831697', 'w27831699', 'w114697074', 'w364846544')
def paris():
    G = np.array([1., .50, .11])
    with at(-600, 330):
        r = R('w27831697', .8); _, z0, z1 = tower(r, 93, 'paris', 4.3, 3.15, gold(.68, 60, .5, .5), crown=((0, -7), (1, -6.4), (1, -5.6), (0, -5.4), (0, -.8), (1.6, 0), (1.6, 1), (.2, 1.4), (-1.2, 9), (-5, 13.5), (-5.2, 13.5)), trim=[(.72, .58, .36)] * 7 + [(.035, .05, .085)] * 3, seed=12); band(r, z1 - 6.2, .3, 'gold', .36, 1.1); band(r, z1 + .3, .4, 'gold', .3, 1.7)
        n, L = outward(r)
        for q in range(len(r)):
            if L[q] < 7: continue
            pl, l = on_edge(r[q], r[(q + 1) % len(r)], z1 + 1.6, .5, -.2); m = max(1, int(l / 6.5))
            for x in (np.arange(m) + .5) / m * l - l / 2: flat(TRIM, pl, shapely.box(x - 1.3, 0, x + 1.3, 3.4).union(Point(x, 3.4).buffer(1.3, 4)), 1.2, -.6, col=(.70, .56, .34), side=(TRIM, (0, 0), (.3, .24, .15)), glow=K(G, .30)); flat(TRIM, pl, shapely.box(x - .7, .5, x + .7, 3.6), 0, .65, col=(.02, .02, .03))
        podium('w33974140', 19, col=(.64, .52, .34), glow=gold(.38, 14, .4), seed=17, cut=Polygon([(-735, 288), (-640, 288), (-640, 362), (-735, 362)]).intersection(osm_poly('w27831699').buffer(2)))
        pr = R('w33974140', 1.5); pl, L = onwall(pr, (-1, 0), gz(-705, 360) + 15.5, .5, .8, 12); letters(pl, 'PARIS', 'didotb', 3.6, 'gold', .4, .5, y=5.5)
        for x, y, d in ((-712, 262, (-1, 0)), (-690, 205, (0, -1))): z = gz(x, y); pl = Plane((x, y, z + 8), (d[1], -d[0], 0) if False else (-d[1], d[0], 0)); letters(pl, 'Le Cabaret', 'snellb', 2.2, 'rose', .4, .3)
        # Arc de Triomphe
        a = R('w114697074', .4); c = a.mean(0); z = gz(*c); W = (.70, .58, .40); g = gold(.75, 14, .4)
        for d, w, dep in (((0, 1), 15, 0), ((0, -1), 15, 0), ((1, 0), 12, 0), ((-1, 0), 12, 0)):
            pl = Plane((c[0] + d[0] * 7.5, c[1] + d[1] * 6, z), (-d[1], d[0], 0)); aw = 3.2 if d[1] else 1.9; ah = 9 if d[1] else 6.5; hole = Polygon([(-aw, -1), (aw, -1)] + [(aw * math.cos(t), ah + aw * math.sin(t)) for t in np.linspace(0, math.pi, 11)]); flat(TRIM, pl, shapely.box(-w / 2, -1, w / 2, 21.5).difference(hole), 0, 0, col=W, glow=g); flat(NEON, pl, hole, 0, -1.2, U('amber', .06)); flat(TRIM, pl, shapely.box(-w / 2, 15, w / 2, 15.8).union(shapely.box(-w / 2, 20.4, w / 2, 21.5)), .6, 0, col=W, side=(TRIM, (0, 0), W), glow=g); flat(TRIM, pl, shapely.box(-w / 2 + .6, 3, -aw - .5, 8).union(shapely.box(aw + .5, 3, w / 2 - .6, 8)), .4, 0, col=(.8, .68, .5), side=(TRIM, (0, 0), W), glow=g)
        box(TRIM, (*c, z + 21), (15, 12, .5), 0, W)
        # balloon sign
        b = R('w364846544', .4); c = b.mean(0); z = gz(*c); rb = 11.; zc = z + 46 - rb
        th = np.linspace(-1.15, math.pi / 2, 15); lathe(TRIM, (c[0], c[1], zc), [(rb * math.cos(t), rb * math.sin(t)) for t in th], 32, (.03, .05, .20), glow=(.012, .016, .085))
        for i in range(24): a = 2 * math.pi * i / 24; tube(NEON, [(c[0] + (rb + .12) * math.cos(t) * math.cos(a), c[1] + (rb + .12) * math.cos(t) * math.sin(a), zc + (rb + .12) * math.sin(t)) for t in np.linspace(-1.1, 1.45, 11)], .13, 3, uv=U('blue' if i % 2 else 'cyan', .5))
        for t, co in ((-.5, 'orange'), (.42, 'orange'), (.85, 'gold'), (-.75, 'gold')): lathe(NEON, (c[0], c[1], zc), [((rb + .2) * math.cos(t), (rb + .2) * math.sin(t)), ((rb + .2) * math.cos(t + .035), (rb + .2) * math.sin(t + .035))], 32, uv=U(co, .5))
        for yaw in (math.pi, math.pi * .5, -math.pi * .5):
            v, t = triangulate(text('Paris', 'snellb', 5.2)); v = v + (0, -1.8); q = v[:, 0] / rb + yaw; add(NEON, np.stack([c[0] + (rb + .5) * np.cos(q), c[1] + (rb + .5) * np.sin(q), zc + v[:, 1]], 1), t[:, :], np.broadcast_to(U('red', 1.), (len(v), 2)), (0, 0, 1))
        lathe(TRIM, (c[0], c[1], z), [(4.6, -1), (4.6, 9), (3.6, 11), (2, 13), (2.4, 15), (4.5, 24.6)], 16, (.6, .48, .25), glow=gold(.4, 8)); [screen(Plane((c[0] + 4.7 * math.cos(a), c[1] + 4.7 * math.sin(a), z + 5), (-math.sin(a), math.cos(a), 0)), 8, 6, 'paris_led', depth=.3) for a in (math.pi, math.pi / 2, -math.pi / 2)]; lamp(c[0] - 14, c[1], zc, (.2, .35, 1), 700, 6)
    eiffel()
def eiffel():
    c = np.array([-686., 324.]); z = gz(-700, 324); H = 165.; M = (.42, .22, .16); yaw = 0.
    # half-scale replica: half widths of the leg group and of a single leg at each height
    hw = lambda h: 31.0 * math.exp(-h / 43.) + 1.35 if h < 143 else 1.35; lw = lambda h: max(6.6 * math.exp(-h / 50.), .8)
    gl = lambda h: np.array([1., .09, .05]) * (.10 if h < 60 else .13) * (2.2 if h > 128 else 1)
    lv = list(np.concatenate([np.linspace(0, 27, 7), np.linspace(30.5, 58, 7), np.linspace(62, 137, 16)]))
    with at(-690, 324):
        P = lambda h, sx, sy, ox, oy: np.array([c[0] + sx * (hw(h) - ox * 2 * lw(h)), c[1] + sy * (hw(h) - oy * 2 * lw(h)), z + h])
        for sx in (-1, 1):
            for sy in (-1, 1):
                for h0, h1 in zip(lv[:-1], lv[1:]):
                    t = .62 if h0 < 60 else .36; merged = hw(h0) < 2 * lw(h0) * 1.02
                    for ox, oy in ((0, 0), (1, 0), (0, 1), (1, 1)):
                        if merged and (ox or oy): continue
                        beam(TRIM, P(h0, sx, sy, ox, oy), P(h1, sx, sy, ox, oy), t, col=M, glow=gl(h0))
                    for (a, b) in (((0, 0), (1, 0)), ((0, 0), (0, 1)), ((1, 0), (1, 1)), ((0, 1), (1, 1))):
                        if merged and (a == (1, 0) or a == (0, 1)): continue
                        beam(TRIM, P(h0, sx, sy, *a), P(h1, sx, sy, *b), t * .42, col=M, glow=gl(h0)); beam(TRIM, P(h0, sx, sy, *b), P(h1, sx, sy, *a), t * .42, col=M, glow=gl(h0)); beam(TRIM, P(h1, sx, sy, *a), P(h1, sx, sy, *b), t * .5, col=M, glow=gl(h0))
        for h in lv[14:]:                        # upper shaft: braces between the four corners
            for (a, b) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): beam(TRIM, P(h, *a, 0, 0), P(h, *b, 0, 0), .22, col=M, glow=gl(h)); beam(TRIM, P(h, *a, 0, 0), P(min(h + 5, 137), *b, 0, 0), .15, col=M, glow=gl(h)); beam(TRIM, P(h, *b, 0, 0), P(min(h + 5, 137), *a, 0, 0), .15, col=M, glow=gl(h))
        for (dx, dy) in ((0, -1), (1, 0), (0, 1), (-1, 0)):          # arches between the feet
            pl = Plane((c[0] + dx * (hw(6) - .5), c[1] + dy * (hw(6) - .5), z), (-dy, dx, 0)); a = np.linspace(.12, math.pi - .12, 25)
            for ro, t in ((19.5, .6), (17.3, .5)): tube(TRIM, [pl.at(ro * math.cos(q) * .98, 6 + ro * math.sin(q), -(.22 * ro * math.sin(q))) for q in a], t * .6, 4, M, glow=gl(20))
            for q in a: beam(TRIM, pl.at(17.3 * math.cos(q) * .98, 6 + 17.3 * math.sin(q), -.22 * 17.3 * math.sin(q)), pl.at(19.5 * math.cos(q) * .98, 6 + 19.5 * math.sin(q), -.22 * 19.5 * math.sin(q)), .25, col=M, glow=gl(20))
        for h, o, t in ((28.4, 1.6, 2.6), (59.5, 1.2, 2.4), (137, 3.2, 3.6)): q = rect(*c, 2 * hw(h), 2 * hw(h)); loft(TRIM, q, [(-.5, z + h - 1), (o, z + h), (o, z + h + t), (o - .4, z + h + t)], (.5, .27, .2), glow=K(gl(h), 1.2), close_top=True); band(q, z + h + t * .4, .30, 'red', .11, o + .05); band(q, z + h + t - .3, .16, 'warm', .3, o + .05)
        lathe(TRIM, (*c, z + 140.6), [(3.4, 0), (3.4, 3), (2.2, 4.4), (2.2, 7.5), (1.1, 9), (.5, 12), (.25, 24)], 12, (.5, .25, .18), glow=K((1, .08, .03), .7)); box('M_Neon_Flicker', (*c, z + 164.6), (.7, .7, .7), 0, uv=U('red', 1.)); band(rect(*c, 5, 5), z + 148.5, .8, 'red', .6, .4)
        for a in np.linspace(0, 2 * math.pi, 9)[:-1]: lamp(c[0] + 20 * math.cos(a), c[1] + 20 * math.sin(a), z + 24, (1, .5, .2), 120, 5)

# ------------------------------------------------------------------ Planet Hollywood, Elara, Harmon Corner, BLVD
@hero('w134921373', 'w134921379', 'w134921371', 'r1606512', 'w1582512320', 'w1582512321', 'r5342155', 'w115670777')
def planet_hollywood():
    with at(-600, 60):
        for k, H, s in (('w134921373', 112, 4), ('w134921379', 74, 7), ('w134921371', 74, 9)):
            r = R(k, .8); fl = 3.15; hl = H * .80; _, z0, z1 = tower(r, H, 'cream', 4.1, fl, gold(.60 if s == 4 else .5, 34, .12, .20), crown=((0, 0), (1.3, .6), (1.3, 2.4), (0, 2.8)), trim=(.70, .60, .44), cglow=K(GOLD, .22), seed=s); band(r, z0 + hl, .9, 'gold', .3, .5); band(r, z1 + .5, .3, 'gold', .11, 1.4)
            if s == 4:
                pl, L = onwall(r, (-1, .3), z1 + 3.6, out=-1.); letters(pl, 'planet', 'avenirh', 5.4, 'orange', .3, .8); rail(pl, 30, 0, 6, 1.5); pl, L = onwall(r, (-1, -.35), z1 + 3.6, out=-1.); letters(pl, 'hollywood', 'avenirh', 5.4, 'orange', .3, .8); rail(pl, 40, 0, 8, 1.5)
                for d in ((-1, .4), (.2, 1), (-.2, -1), (1, 0)): pl, L = onwall(r, d, z0 + hl - 9, out=.6); D = Point(0, 0).buffer(4.6, 16); p = text('ph', 'avenirh', 4.2, track=-.02); p = shapely.affinity.translate(p, 0, -1.6); flat(NEON, pl, D.difference(p), .8, .3, U('red', .3), side=(TRIM, (0, 0), DARK)); flat(NEON, pl, p, .8, .2, U('warm', .2)); lamp(*pl.at(0, 0, 5), (1, .05, .03), 300, 4)
                pl, L = onwall(r, (.2, 1), z0 + 58, out=.4); flat(TRIM, pl, shapely.box(-7, -24, 7, 24), .2, 0, col=(.10, .05, .03), glow=K(GOLD, .3))
        podium('r1606512', 15, col=(.52, .46, .40), glow=tint(WARMW, .12, 12), seed=41, cut=unary_union([osm_poly(k) for k in ('w134921373',)]).intersection(Polygon())); r = R('r1606512', 2); z = gz(-712, 60)
        for y, w, h, n, zc in ((150, 14, 9, 'miracle', 12), (118, 9, 18, 'harmon_v', 19), (78, 18, 11, 'ph_led', 15), (34, 13, 19, 'gp_tall', 18), (-8, 17, 10, 'miracle', 14), (-38, 12, 16, 'abstract_b', 16)): pl = Plane((-722 if y > -20 else -716, y, z + zc), (0, -1, 0)); screen(pl, w, h, n); box(TRIM, (-719, y, z - 1), (2, w * .6, zc), 0, DARK)
        for y in (135, 98, 55, 12): pl = Plane((-721, y, z + 7.5), (0, -1, 0)); letters(pl, {135: 'ABC STORES', 98: 'OCEAN PRIME', 55: 'PLANET HOLLYWOOD', 12: 'MIRACLE MILE'}[y], 'futura', 1.3, {135: 'white', 98: 'ice', 55: 'red', 12: 'gold'}[y], .5, .3)
        # Elara: dark glass slab with an LED wall on its end
        r = R('w1582512320', .8); _, z0, z1 = tower(r, 178, 'aria', 4.4, 3.6, tint((.6, .75, 1), .03), seed=5, crown=((0, 0), (0, 5), (-.6, 5)), trim=(.05, .055, .065))
        for d in ((-1, 0), (0, -1), (0, 1)): pl, L = onwall(r, d, z1 - 5, out=.4); letters(pl, 'ELARA', 'futura', 5 if L > 40 else 3.2, 'white', .3, .4)
        pl, L = onwall(r, (-1, 0), z1 - 58, out=.3); screen(pl, 17, 44, 'elara', depth=.5); letters(pl, 'Hilton Grand Vacations', 'times', 1.5, 'white', .2, .2, .6, y=24.5)
@hero('w1255028419')
def harmon():
    with at(-690, -90):
        r = R('w1255028419', .5); podium('w1255028419', 18, col=(.38, .38, .40), glow=tint(WARMW, .08), seed=51); z = gz(-712, -80)
        P = np.array([(-700, -52), (-711, -58), (-716, -68), (-714.5, -81), (-707, -95), (-694, -107), (-680, -118)]); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); t = np.linspace(0, s[-1], 25); q = np.stack([np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])], 1)
        for _ in range(6): q[1:-1] = q[1:-1] * .5 + (q[:-2] + q[2:]) * .25
        u0, v0, u1, v1, a = ADS['harmon']; n = len(q); V = np.concatenate([np.concatenate([q, np.full((n, 1), z + 11)], 1), np.concatenate([q, np.full((n, 1), z + 29)], 1)]); u = t / s[-1]; h = 18.; asp = s[-1] / h; m = (v1 - v0) * max(0, 1 - a / asp) / 2; e = outward(P)[0]
        T_ = quads(2, n); uv = np.concatenate([np.stack([u0 + (u1 - u0) * u, np.full(n, v0 + m)], 1), np.stack([u0 + (u1 - u0) * u, np.full(n, v1 - m)], 1)]); add(LED, V, T_, uv, (-1, 0, 0)); loft(TRIM, q, [(.3, z + 10.2), (.5, z + 10.2), (.5, z + 11), (0, z + 11)], DARK, closed=False); loft(TRIM, q, [(0, z + 29), (.5, z + 29), (.5, z + 29.8), (-1, z + 29.8)], DARK, closed=False)
        for i in range(0, n, 4): lamp(q[i][0] - 4, q[i][1] - 2, z + 19, adcol('harmon'), 170, 8)
        pl = Plane((-664, -128.4, z + 15), (1, 0, 0)); screen(pl, 16, 13, 'abstract_b'); pl = Plane((-690, -115, z + 8), (.77, -.64, 0)); letters(pl, 'WALGREENS', 'futura', 1.8, 'red', .5, .4)
@hero()
def blvd():
    with at(-690, -330):
        for key, e in list(WAY.items()):
            if key[0] == 'w' and 'geometry' in e and len(e['geometry']) > 3 and ('building' in e['tags'] or 'building:part' in e['tags']):
                p = osm_poly('w%d' % key[1])
                if p.is_empty: continue
                q = p.centroid
                if -722 < q.x < -630 and -470 < q.y < -290: used('w%d' % key[1]); podium('w%d' % key[1], 19 if p.area > 2500 else 14, col=(.45, .42, .40), glow=tint(WARMW, .1), seed=int(q.y) % 7)
        z = gz(-714, -330)
        for y, w, h, n in ((-318, 34, 13, 'blvd'), (-360, 20, 13, 'abstract_a'), (-420, 26, 12, 'blvd')): screen(Plane((-714, y, z + 13), (0, -1, 0)), w, h, n)

# ------------------------------------------------------------------ Bellagio
@hero('w25723909', 'w25723910', 'r1599958', 'w25718288')
def bellagio():
    g = lambda s: (lambda h, H: (.30 + .55 * np.exp(-np.maximum(h, 0) / 28) + .6 * np.exp(-np.maximum(H - h, 0) / 12))[:, None] * AMBER * np.array([1, 1.12, 1.6]) * s); cr = ((0, -15), (.9, -14.6), (.9, -13.6), (0, -13.4), (0, -1), (2., 0), (2., 1.6), (0, 2), (-1.5, 5), (-2, 5)); TC = (.74, .58, .42)
    with at(-1080, 400):
        for k, H, s in (('w25723909', 108, 5), ('w25723910', 92, 3)):
            r = R(k, .8); _, z0, z1 = tower(r, H, 'bellagio', 4.3, 3.25, g(.30), crown=cr, trim=[TC] * 7 + [(.20, .10, .07)] * 2, cglow=K(GOLD, .38), seed=s, top=(6, 3, TC)); band(r, z1 - 14.1, .3, 'amber', .5, 1.); band(r, z1 + .4, .4, 'amber', .5, 2.1)
        c = np.array([-1071., 387.]); z = gz(*c) + 113; q = rect(*c, 19, 19, .45); loft(TRIM, q, [(0, z - 4), (0, z + 7), (1.2, z + 7.6), (1.2, z + 9), (0, z + 9.4)], TC, glow=K(GOLD, .5), close_top=True); lathe(TRIM, (*c, z + 9.4), [(7.2, 0), (7.2, 5), (7.8, 5.4), (7.8, 6.2), (6.6, 6.6), (5.6, 10), (3.2, 12.6), (1.2, 13.6), (1.2, 16), (0, 18)], 24, TC, glow=K(GOLD, .55)); lathe(NEON, (*c, z + 10.2), [(7.4, 0), (7.4, 3.6)], 24, uv=U('gold', .11)); band(q, z + 7.7, .4, 'gold', .5, 1.3)
        for a in (.45, .45 + math.pi / 2, .45 + math.pi, .45 - math.pi / 2): pl = Plane((c[0] + 9.6 * math.cos(a), c[1] + 9.6 * math.sin(a), z + 1.8), (-math.sin(a), math.cos(a), 0)); letters(pl, 'BELLAGIO', 'didotb', 2.7, 'gold', .5, .4)
        podium('r1599958', 13, col=(.60, .48, .34), glow=gold(.16, 10, .5), seed=61); podium('w25718288', 10, shop=False, far='M_Fac_garage')
    lake()
    with at(-830, 160):
        x, y = -806., 176.; z = gz(x, y); S = (.66, .54, .40)
        for h in range(0, 9): loft(TRIM, rect(x, y, 11.5, 5.2), [(0, z + h * 1.1 - 1), (0, z + h * 1.1 + .1)], S if h % 2 else (.36, .24, .18), glow=K(GOLD, .3))
        for s in (1, -1): pl = Plane((x, y + s * 2.7, z), (-s, 0, 0)); screen(pl, 10, 14.5, 'bellagio', y=17.5, col=S); letters(pl, 'BELLAGIO', 'didotb', 1.7, 'gold', .5, .4, 1.2, y=26.4); flat(TRIM, pl, shapely.box(-5.8, 25, 5.8, 29.6), 1.1, 0, col=S, side=(TRIM, (0, 0), S), glow=K(GOLD, .25))
        box(TRIM, (x, y, z + 9), (11.4, 5.2, 20.6), 0, S, glow=GOLD * .2); lathe(TRIM, (x, y, z + 29.6), [(3, 0), (3, 3), (3.4, 3.3), (2.4, 5), (0, 7.4)], 16, S, glow=K(GOLD, .6))
def lake():
    p = [osm_poly(k[0] + str(k[1])) for k, e in WAY.items() if e.get('tags', {}).get('natural') == 'water' or e.get('tags', {}).get('water')]; p = max((q for q in p if not q.is_empty), key=lambda q: q.area if -960 < q.centroid.x < -780 else 0); big = biggest(p); r = ccw(big, .8); zs = ground(r[:, 0], r[:, 1]); lvl = float(np.percentile(zs, 20)) - 1.2
    LAKE.update(poly=big, z=lvl); NODES['bellagio_lake'] = dict(t=(big.centroid.x, big.centroid.y, lvl), chunk='hero', extras=dict(level=lvl))
    with use('hero', 'bellagio_lake'): v, t = triangulate(big.buffer(.6)); add('M_Water_Lake', np.concatenate([v, np.full((len(v), 1), lvl)], 1), t, v / 20, (0, 0, 1))
    # main fountain line: a gentle arc across the lake, 1000 ft long
    m = big.minimum_rotated_rectangle; q = np.array(m.exterior.coords); NODES['fountain_center'] = dict(t=(-868., 372., lvl), chunk='hero', extras=dict(length=210., yaw=float(FYAW)))
    with at(-870, 380):
        loft(TRIM, r[::-1], [(0, lvl - .6), (0, lvl + 1.6), (.7, lvl + 1.6), (.7, lvl + 2.5), (0, lvl + 2.5)][::1], (.62, .54, .42), glow=K(GOLD, .05))
        L = LineString(np.concatenate([r, r[:1]]))
        for s in np.arange(0, L.length, 11.5):
            a = L.interpolate(s); b = np.array([a.x, a.y]); o = L.buffer(1.4); n = np.array([a.x - big.centroid.x, a.y - big.centroid.y]); n /= np.hypot(*n); b = b + n * 1.6
            if CORRIDOR.buffer(2).contains(Point(*b)): continue
            z = gz(*b); tube(TRIM, [(*b, z), (*b, z + 3.4)], .07, 5, (.05, .06, .05)); lathe(NEON, (*b, z + 3.4), [(0, 0), (.26, .2), (.26, .45), (0, .7)], 6, uv=U('warm', .36)); lamp(*b, z + 3.6, WARMW, 20, 1.6)
FYAW = math.pi / 2 + .02
material('M_Water_Lake', base=(.006, .010, .014), rough=.12, metal=0., bake=False, vcol=False); material('M_Water', base=(.006, .010, .014), rough=.15, bake=False, vcol=False)

# ------------------------------------------------------------------ CityCenter and Cosmopolitan
@hero('w134795273', 'w27897905', 'w472669744', 'w1212809711')
def cosmopolitan():
    rng = np.random.default_rng(5)
    with at(-900, 40):
        for k, H, s in (('w134795273', 178, 1), ('w27897905', 178, 6)):
            r = R(k, .8); _, z0, z1 = tower(r, H, 'cosmo', 4.4, 3.45, tint((.5, .6, 1), .05, 40), seed=s, crown=((0, 0), (.3, 0), (.3, 4), (0, 4)), trim=(.05, .06, .08)); n, L = outward(r)
            for q in range(len(r)):
                if L[q] < 6: continue
                pl, l = on_edge(r[q], r[(q + 1) % len(r)], z0, .5, .35)
                for _ in range(int(l * H / 330)): x = rng.uniform(-l / 2, l / 2 - 5); f = int(rng.integers(8, 50)) * 3.45; flat(NEON, pl, shapely.box(x, f, x + rng.uniform(3, min(9, l / 2)), f + .28), 0, .05, U('blue', .5 if rng.random() < .4 else .2))
        r = R('w27897905', .8); z1 = gz(*r.mean(0)) + 178
        for d in ((0, 1), (0, -1)): pl, L = onwall(r, d, z1 + 5, out=-2); letters(pl, 'THE COSMOPOLITAN', 'hneue', 4., 'white', .36, .5); rail(pl, 62, 0, 9, 1.5)
        r = R('w134795273', .8); z1 = gz(*r.mean(0)) + 178; b = r.max(0), r.min(0)
        for d, w in (((1, 0), 40), ((0, 1), 48), ((0, -1), 48)):      # crumpled gold crown and media glass under it
            pl, L = onwall(r, d, z1 + 2, out=.8); w = min(w, L); g = np.random.default_rng(3); m = 14; top = np.linspace(11, 6, m + 1)
            for i in range(m):
                xs = (-w / 2 + w * i / m, -w / 2 + w * (i + 1) / m); 
                for yy in range(3): a = g.uniform(.12, .55); ya, yb = yy / 3, (yy + 1) / 3; tr = Polygon([(xs[0], top[i] * ya), (xs[1], top[i + 1] * ya), (xs[1], top[i + 1] * yb)]); t2 = Polygon([(xs[0], top[i] * ya), (xs[1], top[i + 1] * yb), (xs[0], top[i] * yb)]); flat(TRIM, pl, tr, 0, .5, col=(.8, .6, .3), glow=K(GOLD, a)); flat(TRIM, pl, t2, 0, .5, col=(.8, .6, .3), glow=K(GOLD, g.uniform(.12, .55)))
            flat(NEON, pl, Point(-w / 2 + 6, 6).buffer(3, 16).difference(Point(-w / 2 + 6.6, 6).buffer(2, 12)), .3, .6, U('white', .3))
            for i in range(11): y = -6 - i * 3.45; x0 = -w / 2 + g.uniform(0, 4) + max(0, i - 6) * 3; flat(NEON, pl, shapely.box(x0, y, x0 + w * g.uniform(.4, .62), y + 2.2), 0, .1, U('cyan', .06 if i % 3 else .11))
            for x in (-w * .1, w * .25): lamp(*pl.at(x, -8, 10), (.1, .7, 1), 500, 8)
        podium('w472669744', 26, col=(.12, .13, .15), glow=tint((.6, .5, 1), .07), seed=71); podium('w1212809711', 20, col=(.12, .13, .15), glow=tint((.6, .5, 1), .07), seed=72, cut=osm_poly('w472669744')); r = R('w472669744', 2)
        x = -795.; z = gz(-792, 30)
        for y, w, h, n in ((104, 7, 24, 'cosmo'), (-36, 9, 26, 'col_ice')): screen(Plane((x, y, z + (17 if h > 20 else 15)), (0, 1, 0)), w, h, n)
@hero('w134932949', 'w52175577', 'w134932948', 'r20214578', 'w134930090', 'w134930092', 'w134930088', 'w134930089', 'w134930091', 'w52175576', 'w52134608', 'w52134834', 'w52134835', 'w52194829', 'w1421481100')
def citycenter():
    with at(-1100, -150):
        for k, H in (('w134932949', 160), ('w52175577', 169), ('w134932948', 135)):
            if (k[0], int(k[1:])) in WAY: r = R(k, .8); _, z0, z1 = tower(r, H, 'vdara', 4.4, 3.2, tint((.8, .85, 1), .05), seed=H, trim=(.3, .32, .34)); pl, L = onwall(r, (.3, 1), z1 - 9, out=.5); letters(pl, 'VDARA', 'futura', 5, 'white', .3, .4) if H == 169 else None
        for k, H, top in (('w134930090', 152, 1), ('w134930092', 172, 1), ('w134930088', 92, 0), ('w134930089', 58, 0), ('w134930091', 58, 0)):
            r = R(k, .8); _, z0, z1 = tower(r, H, 'aria', 4.4, 3.35, tint((.75, .85, 1), .05), seed=H, crown=((0, 0), (.4, 0), (.4, 7.5 if top else 2.5), (0, 7.5 if top else 2.5)), trim=(.7, .66, .5), cglow=K((1, .85, .5), .42 if top else .12))
            if top: [letters(onwall(r, d, z1 + 1.6, out=.9)[0], 'ARIA', 'futura', 4.2, 'white', .5, .4) for d in ((1, -.4), (-.4, .9), (.6, .8))]
        if ('w', 52175576) in WAY: podium('w52175576', 18, col=(.3, .32, .35), glow=tint((.8, .85, 1), .05), shop=False, seed=5)
        for k, s in (('w52134834', 1), ('w52134835', -1)):            # Veer: two leaning blocks
            r = R(k, .8); z = gz(*r.mean(0)); H = 125; lean = np.array([math.tan(math.radians(4.6)) * H * s, 0]); n = len(r)
            for i in range(n):
                a, b = r[i], r[(i + 1) % n]; l = np.hypot(*(b - a)); m = 7; hs = np.linspace(0, 1, m); P = np.array([[*(q + lean * h), z + h * H] for h in hs for q in (a, b)]); d = (b - a) / max(l, 1e-6); add('M_Fac_condo', P, quads(m, 2), np.array([[u * round(l / 4.2) / 16, h * 37 / 16] for h in hs for u in (0, 1)]), (d[1], -d[0], 0), (1.1, .9, .4), np.full((2 * m, 3), .03))
            cap('M_Roof', Polygon(r + lean), z + H, (.4, .4, .4))
        r = R('w52194829', .8); _, z0, z1 = tower(r, 156, 'office', 4.2, 3.4, tint((.7, .8, 1), .05), seed=3, trim=(.2, .22, .25), top=(5, 6, (.2, .2, .2))); [letters(onwall(r, d, z1 - 8, out=.5)[0], 'WALDORF ASTORIA', 'didotb', 2.9, 'gold', .5, .4) for d in ((1, .1), (0, 1), (-.4, .9))]
    with at(-850, -170):
        # Crystals: folded metal shards over the shops
        p = osm_poly('w52134608'); z = gz(-800, -180); g = np.random.default_rng(12); r = ccw(p, 1.); podium('w52134608', 17, col=(.42, .43, .46), glow=tint((.8, .85, 1), .10), seed=81)
        pts = np.concatenate([r, np.array([[-830, -170], [-860, -200], [-900, -160], [-930, -190], [-840, -230], [-815, -215], [-870, -140], [-815, -150], [-950, -150]])]); hs = np.concatenate([g.uniform(17, 24, len(r)), g.uniform(26, 40, 9)])
        from scipy.spatial import Delaunay
        t = Delaunay(pts).simplices; t = np.array([q if np.linalg.det([pts[q[1]] - pts[q[0]], pts[q[2]] - pts[q[0]]]) > 0 else q[::-1] for q in t if p.buffer(1.5).contains(Point(*pts[q].mean(0)))]); P = np.concatenate([pts, (z + hs)[:, None]], 1)[t].reshape(-1, 3); add(TRIM, P, np.arange(len(P)).reshape(-1, 3), None, None, np.repeat(g.uniform(.30, .52, len(t)), 3)[:, None] * np.array([1, 1.02, 1.06]), np.repeat(g.uniform(.03, .13, len(t)), 3)[:, None] * np.array([.8, .9, 1.]))
        for y, s, h in ((-150, 'LOUIS VUITTON', 2.6), (-200, 'GUCCI', 2.4), (-240, 'PRADA', 2.6), (-275, 'TIFFANY & CO.', 1.9)): pl = Plane((-787.5, y, z + 12), (0, 1, 0)); letters(pl, s, 'futura', h, 'white', .5, .3); flat('M_Fac_shops', pl, shapely.box(-16, -11, 16, -3), 0, .3, uvmap=lambda v: np.stack([v[:, 0] / 74, (v[:, 1] + 11) / 45], 1), glow=(.2, .2, .2))
        # ARIA pylon at Harmon
        x, y = -790.4, -66.; z = gz(x, y)       # race still 640 looks past it: its east edge is west of x -782
        for s in (1, -1): pl = Plane((x, y + s * 1.6, z), (-s, 0, 0)); screen(pl, 9.6, 34, 'aria', y=25, col=(.25, .26, .28)); letters(pl, 'ARIA', 'futura', 3., 'white', .5, .4, 1., y=44.5); flat(TRIM, pl, shapely.box(-5.3, 0, 5.3, 49), .5, 0, col=(.25, .26, .28))
        box(TRIM, (x, y, z), (10.6, 3.2, 49), 0, (.25, .26, .28)); p = [k for k, e in WAY.items() if 'Arte Museum' in e.get('tags', {}).get('name', '')]
        if p: key = 'w%d' % p[0][1]; used(key); podium(key, 17, col=(.2, .2, .23), glow=tint(PURPLE, .1), seed=7); pl, L = onwall(R(key, 1.), (.9, .3), z + 13, out=.6); screen(pl, 22, 10, 'abstract_a')

# ------------------------------------------------------------------ further south and east
@hero('w276427203', 'w1421481074', 'w358923855', 'w27831695', 'w115093734', 'w116770006', 'w111380664', 'w135020970', 'w1468590525')
def others():
    with at(-420, -230):
        r = R('w276427203', .8); _, z0, z1 = tower(r, 120, 'condo', 4.2, 3.2, gold(.16, 40, 1.2, .3), seed=2, trim=(.6, .5, .36), cglow=K(GOLD, .5), crown=((0, 0), (1.2, .5), (1.2, 2.6), (0, 3))); band(r, z1 + .6, .5, 'gold', .3, 1.3); pl, L = onwall(r, (-1, 0), z1 - 6, out=.5); letters(pl, "MARRIOTT'S GRAND CHATEAU", 'times', 1.9, 'red', .3, .3)
    with at(-1040, -560):
        r = R('w27831695', .8); _, z0, z1 = tower(r, 104, 'cream', 4.2, 3.2, tint((.35, .9, .5), .07, 40, .8), seed=4); [letters(onwall(r, d, z1 - 9, out=.5)[0], 'PARK MGM', 'futura', 6, 'white', .5, .4) for d in ((.8, .6), (.8, -.6), (0, 1))]
        x, y = -796., -560.; z = gz(x, y); [screen(Plane((x, y + s * 1.8, z), (-s, 0, 0)), 15, 40, 'parkmgm', y=29) for s in (1, -1)]; box(TRIM, (x, y, z), (12, 3, 9), 0, DARK)
    with at(-400, -780):
        r = R('w115093734', .8); _, z0, z1 = tower(r, 86, 'mgm', 4.2, 3.05, tint((.12, 1, .42), .026, 60, 1.2, .5), seed=6, trim=(.01, .06, .03), cglow=K((.1, 1, .4), .10)); band(r, z1 + .3, .6, 'green', .06, .7); [letters(onwall(r, d, z1 - 12, out=.5)[0], 'MGM   GRAND', 'futurab', 6. if d[1] == 0 else 3.6, 'gold', .06, .4) for d in ((0, 1), (-1, 0), (1, 0))]
        x, y = -708., -700.; z = gz(x, y); [screen(Plane((x, y + s * 1.8, z), (-s, 0, 0)), 20, 26, 'mgm', y=24) for s in (1, -1)]; letters(Plane((x, y + 2, z + 40), (-1, 0, 0)), 'MGM', 'futurab', 5, 'gold', .6, .5)
    if ('w', 111380664) in WAY:
        with at(-900, 2100): r = R('w111380664', .8); _, z0, z1 = tower(r, 188, 'aria', 4.4, 3.1, gold(.2, 80, .8, .6), seed=9, col=(1.6, 1.1, .5), trim=(.5, .34, .12), cglow=K(GOLD, .5)); [letters(onwall(r, d, z1 - 7, out=.5)[0], 'TRUMP', 'times', 6, 'gold', .5, .4) for d in ((1, 0), (0, -1), (0, 1))]
    r = ccw(osm_poly('w1468590525'), 2.); c = r.mean(0)
    with at(*c):
        # Athletics ballpark, half built: concrete bowl, three of five roof trusses, cranes
        z = gz(*c); wall('M_Fac_shell', r, z - 2, z + 24, 6., 5., seed=3); loft(TRIM, r, [(0, z + 24), (0, z + 25), (-26, z + 9)], (.35, .34, .33))
        for i in range(3): a = c + (-70 + i * 45, -80); pts = [(a[0] + 12 * math.sin(math.pi * t), a[1] + 160 * t, z + 25 + 34 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 21)]; tube(TRIM, pts, 1.1, 5, WHITE, glow=(.05, .05, .06)); tube(TRIM, [(p[0] + 3, p[1], p[2] - 5) for p in pts], .7, 5, WHITE, glow=(.05, .05, .06)); [beam(TRIM, p, (q[0] + 3, q[1], q[2] - 5), .4, col=WHITE, glow=(.05, .05, .06)) for p, q in zip(pts[:-1], pts[1:])]
