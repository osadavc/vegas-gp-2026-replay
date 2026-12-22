"""Things that stand over or beside the circuit all year: footbridges, monorail viaduct, traffic signals, street-name signs."""
from fabric import *
BR = []                                                       # footbridge decks, for the notes and the clearance check
def path(pts): return np.array(pts, float)
def outside(p, d, m=2.2):
    """Move a point along d until it is clear of the circuit walls."""
    C = KEEPOUT.buffer(m); p = np.array(p, float); d = np.array(d, float) / np.hypot(*d)
    for _ in range(60):
        if not C.contains(Point(*p)): break
        p = p + d * .5
    return p
def footbridge(name, pts, w=6.5, style='cream', clear=5.6, ends=(1, 1), col=(.66, .60, .49), glow=None, light='warm', tower_h=6.2, dim=1.):
    q = path(pts); d0, d1 = q[0] - q[1], q[-1] - q[-2]; q[0] = outside(q[0], d0); q[-1] = outside(q[-1], d1); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))]); m = np.stack([np.interp(np.linspace(0, s[-1], 40), s, q[:, k]) for k in (0, 1)], 1); d, _, wd, zt = track(m[:, 0], m[:, 1]); over = d < wd; base = float(zt[over].max()) if over.any() else float(np.max(ground(m[:, 0], m[:, 1])))
    z = base + clear; t = 1.25; w0 = np.array([1., .80, .50]) if glow is None or style == 'cream' else np.asarray(glow); w0 = w0 * dim; g = K(w0, .11); g2 = K(w0, .24); BR.append((name, round(z, 2), over.any()))
    ring = LineString(q).buffer(w / 2, cap_style='flat', join_style='mitre'); r = ccw(ring, .05); n, L = outward(r)
    with at(*m[len(m) // 2]):
        cap(TRIM, Polygon(r), z, tuple(np.array((.42, .40, .37)) * max(dim, .3)), down=True, glow=K(WARMW, .10 * dim)); cap('M_Paving', Polygon(r), z + t, (1, 1, 1), uv=lambda v: v / 5., glow=K(WARMW, .12 * dim))
        ends_ = [k for k in range(len(r)) if L[k] < w * 1.05 and min(np.hypot(*((r[k] + r[(k + 1) % len(r)]) / 2 - e)) for e in (q[0], q[-1])) < 1.]
        for k in range(len(r)):
            a, b = r[k], r[(k + 1) % len(r)]
            if L[k] < .3 or k in ends_: continue
            e = np.array([a, b]); pl, l = on_edge(a, b, z, .5, 0.)
            if style == 'cream':
                loft(TRIM, e, [(.0, z - .1), (.25, z), (.25, z + .35), (.05, z + .5), (.05, z + 1.05), (.35, z + 1.2), (.35, z + 1.45), (0, z + 1.5)], col, closed=False, glow=g2); loft(TRIM, e, [(.2, z + 2.42), (.2, z + 2.62), (-.12, z + 2.62)], col, closed=False, glow=g2); loft(TRIM, e[::-1], [(.12, z + 1.4), (.12, z + 2.6)], tuple(np.array(col) * .6), closed=False, glow=g)
                for x in np.arange(-l / 2 + .3, l / 2, .42): c = pl.at(x, 1.5, .02); beam(TRIM, c, c + (0, 0, .95), .17, col=col, glow=(w0 * .18))
                for x in np.linspace(-l / 2 + .4, l / 2 - .4, max(2, int(l / 5.5))): flat(TRIM, pl, shapely.box(x - .36, 1.35, x + .36, 2.8), .32, 0, col=col, side=(TRIM, (0, 0), col), glow=g2); flat(NEON, pl, shapely.box(x - .10, 2.86, x + .10, 3.15), .0, .2, U(light, .3))
            elif style == 'glass':
                loft(TRIM, e, [(0, z - .05), (.18, z), (.18, z + t), (0, z + t)], col, closed=False, glow=g); band(e, z - .02, .10, light, .5, .22, closed=False); flat('M_Dark', pl, shapely.box(-l / 2, t, l / 2, t + 1.35), 0, .06, col=(.10, .13, .16), glow=K((.7, .85, 1), .35)); loft(TRIM, e, [(.12, z + t + 1.35), (.12, z + t + 1.45), (-.1, z + t + 1.45)], (.6, .62, .64), closed=False, glow=g2)
                for x in np.arange(-l / 2 + .8, l / 2, 1.6): c = pl.at(x, t, .1); beam(TRIM, c, c + (0, 0, 1.4), .07, col=(.6, .6, .62), glow=(.1, .11, .12))
            else:                                             # enclosed white gallery
                loft(TRIM, e, [(0, z - .05), (.12, z), (.12, z + 1.6), (0, z + 1.6)], col, closed=False, glow=g); flat('M_Fac_shops', pl, shapely.box(-l / 2, 1.6, l / 2, 3.7), 0, .03, uvmap=lambda v: np.stack([v[:, 0] / 4 / 16, (v[:, 1] - 1.45) / 13.], 1), glow=K((.7, .8, 1), .12)); loft(TRIM, e, [(.12, z + 3.7), (.12, z + 4.5), (-.4, z + 4.7)], col, closed=False, glow=g); band(e, z + 1.52, .08, light, .5, .16, closed=False)
        if style == 'tube': cap(TRIM, Polygon(r), z + 4.65, (.5, .5, .5))
        for i, x in enumerate(np.arange(5, s[-1], 9.)): c = [np.interp(x, s, q[:, k]) for k in (0, 1)]; box(NEON, (*c, z - .06), (1.1, .16, .05), 0, uv=U(light, .5 if dim == 1 else .06), bottom=True); lamp(*c, z - 1.2, WARMW, 7 * dim, 1.4); lamp(*c, z + t + 3, WARMW, 7, 1.5)
        for e, dr, on in ((q[0], d0, ends[0]), (q[-1], d1, ends[1])):          # stair and escalator tower at each end
            if not on: continue
            u = dr / np.hypot(*dr); c = np.array(e) + u * 4.2; zf = gz(*c); yaw = math.atan2(u[1], u[0]); f = rect(*c, 8.6, w + 3.2, yaw); top = z + t + tower_h; zf2 = zf - .5
            if CORRIDOR.intersects(Polygon(f)): c = c + u * 3; f = rect(*c, 8.6, w + 3.2, yaw)
            loft(TRIM, f, [(0, zf2), (0, zf2 + .6), (-.1, zf2 + .7), (-.1, z - .1), (.35, z), (.35, z + .45), (-.1, z + .6), (-.1, top - .8), (.45, top - .5), (.45, top), (0, top + .1)], col, glow=(lambda h, H: (.05 + .20 * np.exp(-h / 3.) + .13 * np.exp(-np.abs(h - (z - zf2)) / 2))[:, None] * w0), close_top=True)
            for k in range(4):
                p2, l = on_edge(f[k], f[(k + 1) % 4], z + t, .5, -.08); hw = l * .30; flat(NEON if style == 'cream' else 'M_Dark', p2, shapely.box(-hw, .1, hw, 2.9).union(Point(0, 2.9).buffer(hw * .55) if style == 'cream' else Polygon()), 0, .05, U('gold', .06), col=(.05, .06, .08)); p3, l = on_edge(f[k], f[(k + 1) % 4], zf, .5, -.05); flat(NEON, p3, shapely.box(-hw, .3, hw, 3.1), 0, .06, U(light, .06))
def footbridges():
    V = (.66, .59, .46)
    footbridge('Flamingo north (Caesars Palace to Vanderpump)', [(-801, 650), (-775, 649), (-740, 624), (-732, 618)], 7.5); footbridge('Flamingo south (Bellagio to Horseshoe)', [(-806, 520), (-728, 521)], 7.5)
    footbridge('Flamingo east', [(-697, 546), (-696, 592)], 6.5); footbridge('Flamingo west', [(-836, 541), (-837, 587)], 6.5)
    W, BL, DK = (.52, .54, .57), np.array([.62, .78, 1.]), (.20, .21, .22)     # still 90: nothing crosses below 21.6 m at Harmon, and the pole lap shows a dark deck
    footbridge('Harmon north (Cosmopolitan to Harmon Corner)', [(-810, -25), (-788, -25), (-725, -62)], 7, 'glass', clear=7.4, col=DK, glow=BL, light='ice', dim=.22); footbridge('Harmon east', [(-687, -176), (-681, -128), (-680, -113)], 6, 'glass', col=W, glow=BL, light='ice'); footbridge('Harmon west', [(-802, -40), (-798, -68), (-795, -88), (-793, -106), (-801, -124)], 6, 'glass', clear=7.4, col=DK, glow=BL, light='ice', ends=(0, 1), dim=.22)
    footbridge('Venetian to Mirage site', [(-629, 1511), (-577, 1487)], 7.5, col=V, glow=OLIVE); footbridge('Treasure Island walk', [(-583, 1671), (-545, 1647)], 6, col=V, glow=OLIVE, ends=(1, 0)); footbridge('Sands Avenue (Palazzo to Wynn)', [(-402, 1733), (-368, 1787)], 7, col=V, glow=OLIVE); footbridge('Spring Mountain (Treasure Island to Fashion Show)', [(-545, 1753), (-513, 1799)], 7, col=V, glow=OLIVE); footbridge('Strip north (Fashion Show to Wynn)', [(-435, 1884), (-381, 1851)], 7, 'glass', col=W, glow=WARMW)
    footbridge('Sphere (Venetian Expo to Sphere)', [(127, 1350), (107, 1384), (89, 1407), (71, 1417), (31, 1411), (-8, 1412)], 5.5, 'tube', clear=5.9, col=(.62, .63, .66), glow=(.8, .85, 1), light='violet', ends=(0, 0)); footbridge('Koval north', [(47, 1415), (42, 1469)], 5, 'tube', clear=5.9, col=(.62, .63, .66), glow=(.8, .85, 1), light='violet', ends=(0, 1))
    print('  footbridges', [(n[:26], z) for n, z, o in BR if o])
def monorail():
    a, b = [line(WAY[('w', k)]) for k in (43875943, 395310512)]; C = CORRIDOR.buffer(.9); out = {}
    for tag, q in (('a', a), ('b', b)):
        s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))]); t = np.arange(0, s[-1], 6.); p = np.stack([np.interp(t, s, q[:, k]) for k in (0, 1)], 1); p[1:-1] = p[1:-1] * .5 + (p[:-2] + p[2:]) * .25; z = ground(p[:, 0], p[:, 1]); k = np.ones(21) / 21; z = np.convolve(np.pad(z, 10, 'edge'), k, 'valid') + 9.4; out[tag] = (p, z); d = np.gradient(p, axis=0); d /= np.hypot(*d.T)[:, None]; n = np.stack([d[:, 1], -d[:, 0]], 1); col = (.44, .43, .41)
        for i in range(0, len(p) - 1, 24):                  # beam in pieces, so culling zones stay small
            j = slice(i, min(i + 25, len(p))); P, N, Z = p[j], n[j], z[j]; m = len(P)
            if m < 2: continue
            with at(*P[m // 2]):
                for o0, z0, o1, z1 in ((.36, -1.5, .33, 0), (.33, 0, -.33, 0), (-.33, 0, -.36, -1.5), (-.36, -1.5, .36, -1.5)): V = np.concatenate([np.c_[P + N * o0, Z + z0], np.c_[P + N * o1, Z + z1]]); add(TRIM, V, quads(2, m), None, None, col)
    T_ = cKDTree(out['b'][0]); p, z = out['a']; d2, j2 = T_.query(p); n = 0; last = {}
    def pillar(c, zt, u=None, half=0.):
        nonlocal n
        if C.contains(Point(*c)): return
        zf = gz(*c); n += 1
        with at(*c):
            lathe(TRIM, (*c, zf - .5), [(.95, 0), (.95, zt - zf - 3.4), (1.3, zt - zf - 2.3)], 12, (.42, .41, .39))
            if u is not None: a_, b_ = np.array(c) - u * half, np.array(c) + u * half; beam(TRIM, (*a_, zt - 2.1), (*b_, zt - 2.1), 1.5, 1.2, (.42, .41, .39)); [box(TRIM, (*(np.array(c) + u * half * s * .98), zt - 2.7), (.2, 1.5, 1.2), math.atan2(u[1], u[0]), (.42, .41, .39)) for s in (-1, 1)]
    for i in range(0, len(p), 5):
        if d2[i] < 11: c = (p[i] + out['b'][0][j2[i]]) / 2; u = out['b'][0][j2[i]] - p[i]; pillar(c, (z[i] + out['b'][1][j2[i]]) / 2, u / max(np.hypot(*u), .1), d2[i] / 2 + .7); last[int(j2[i]) // 5] = 1
        else: pillar(p[i], z[i] + .2)
    da = cKDTree(p).query(out['b'][0])[0]
    for i in range(0, len(out['b'][0]), 5):
        if da[i] >= 11: pillar(out['b'][0][i], out['b'][1][i] + .2)
    print('  monorail pillars', n)
    k = int(np.argmin(np.hypot(*(p - (27, 1300)).T)))                  # one train, stopped short of Sands Avenue
    for c in range(4):
        i = k + c * 2; u = p[i + 1] - p[i]; m = (p[i] + p[i + 1]) / 2; yaw = math.atan2(u[1], u[0])
        with at(*m): box(TRIM, (*m, z[i] - .9), (11.4, 2.5, 3.6), yaw, (.55, .55, .57)); [flat(NEON, Plane((*(m + np.array([math.sin(yaw), -math.cos(yaw)]) * s * 1.27), z[i] + 1.1), (s * math.cos(yaw), s * math.sin(yaw), 0)), shapely.box(-5.2, -.45, 5.2, .75), 0, .02, U('warm', .06)) for s in (1, -1)]
# ---------------------------------------------------------------- signals
def signal(p, arm, names, L=9.5, green=True):
    """Clark County mast arm: pole, 7 m high arm with signal heads, lit street-name sign, luminaire on top."""
    p = np.array(p, float); u = np.array(arm, float) / np.hypot(*arm); z = gz(*p); G = (.10, .105, .11); zt = z + 6.9
    with at(*p):
        tube(TRIM, [(*p, z - .2), (*p, z + 9.6)], .16, 7, G); tube(TRIM, [(*p, z + 9.4), (*(p + u * .5), z + 10.1), (*(p + u * 2.6), z + 10.4)], .07, 5, G); c = p + u * 2.9; box(TRIM, (*c, z + 10.35), (.9, .36, .12), math.atan2(u[1], u[0]), G); box(NEON, (*c, z + 10.28), (.7, .3, .07), math.atan2(u[1], u[0]), uv=U('warm', .8), bottom=True); lamp(*c, z + 9.6, WARMW, 14, 2)
        tube(TRIM, [(*p, zt - .5), (*(p + u * 1.2), zt), (*(p + u * L), zt + .35)], .10, 6, G); f = np.array([u[1], -u[0]])
        for s in (1, -1):
            pl = Plane((*(p + u * L * .30), zt + .1), (s * u[0], s * u[1], 0)); nm = names[0]; tx = text(nm, 'gillb', .33); w = tx.bounds[2] - tx.bounds[0] + .5; flat(NEON, pl, shapely.box(-w / 2, -.36, w / 2, .36), .05, .08, U('green', .02), side=(TRIM, (0, 0), G)); flat(NEON, pl, shapely.affinity.translate(tx, 0, -.16), 0, .15, U('white', .11))
            for t_ in (.62, .96):
                q = Plane((*(p + u * L * t_), zt - .1), (s * u[0], s * u[1], 0)); flat(TRIM, q, shapely.box(-.24, -.62, .24, .62), .16, .02, col=(.02, .02, .02), side=(TRIM, (0, 0), (.02, .02, .02)))
                for i, c_ in enumerate(('red', 'amber', 'lime')): on = green is not None and (i == 2) == green and i != 1; flat(NEON if on else TRIM, q, Point(0, .39 - i * .39).buffer(.15, 4), 0, .19, U(c_, .8), col=(.03, .03, .03))
def boulevard_arms():
    """Two white arms across the Boulevard at Paris Drive with seven dark heads, and the Flamingo Road sign (positions solved from race still 90, +-3 m)."""
    W_, G = (.62, .62, .60), (.02, .02, .022); gl = (.20, .20, .19)
    for y, z, pole, tip in ((121.2, 21.25, -1, -768.2), (118.8, 20.85, 1, -773.2), (575., 20.1, 1, -773.)):
        p = outside((-770. + pole * 2, y), (pole, 0), 1.); zf = gz(*p); k = np.sign(tip - p[0])
        with at(*p):
            tube(TRIM, [(*p, zf - .2), (*p, z + 1.4)], .17, 8, W_, glow=gl); tube(TRIM, [(*p, z - .35), (p[0] + k * 1.6, y, z), (tip, y, z)], .15, 8, W_, glow=gl)
            if y > 500:
                pl = Plane((-770.3, y - .16, 19.25), (1, 0, 0)); flat(NEON, pl, shapely.box(-1.7, -.25, 1.7, .25), .05, .0, U('green', .06), side=(TRIM, (0, 0), G)); flat(NEON, pl, shapely.affinity.translate(text('Flamingo', 'gillb', .34), -.25, -.12), 0, .07, U('white', .24)); flat(NEON, pl, shapely.affinity.translate(text('RD', 'gillb', .14), 1.35, .04), 0, .07, U('white', .24)); flat(NEON, pl, shapely.affinity.translate(text('2200', 'gillb', .13), 1.35, -.17), 0, .07, U('white', .24))
                for x in (-771.6, -769.): beam(TRIM, (x, y - .1, 19.5), (x, y, 20.1), .05, col=G)
                continue
            for x, zb in (((-774.6, 20.35), (-773.5, 20.2), (-772., 20.45), (-770.4, 20.1)) if pole < 0 else ((-769.3, 20.35), (-767.5, 20.4), (-766.7, 20.15))):
                q = Plane((x, y - .16, zb + .55), (1, 0, 0)); flat(TRIM, q, shapely.box(-.225, -.55, .225, .55), .24, .0, col=G, side=(TRIM, (0, 0), G)); [flat(TRIM, q, Point(0, .35 - i * .35).buffer(.13, 4), .10, .02, col=(.05, .05, .045), side=(TRIM, (0, 0), G)) for i in range(3)]
def signals():
    LV, FL, HA, KO, SA, SM = 'Las Vegas Blvd', 'Flamingo Rd', 'Harmon Ave', 'Koval Ln', 'Sands Ave', 'Spring Mountain Rd'; n = 0
    X = [((-757, 568), (0, 1), LV, FL, 15, 15), ((-478, 1772), (.55, .83), LV, SM, 17, 13), ((-752, -84), (0, 1), LV, HA, 14, 14), ((40, 1436), (1, -.05), SA, KO, 10, 13), ((60, -156), (0, 1), KO, HA, 11, 12), ((52, 573), (0, 1), KO, FL, 11, 13), ((-268, -163), (1, 0), HA, 'Audrie St', 12, 8), ((-476, -163), (1, 0), HA, 'Miracle Mile Dr', 12, 8), ((-756, 865), (0, 1), LV, 'Caesars Palace Dr', 15, 8), ((-650, 1393), (.35, .94), LV, 'Venetian Dr', 15, 8), ((-598, 1535), (.42, .9), LV, 'Mystère Dreams Ave', 15, 7), ((36, 1086), (0, 1), KO, 'Westchester Dr', 10, 7), ((34, 875), (0, 1), KO, 'Winnick Ave', 10, 7), ((346, 1440), (1, -.1), SA, 'Country Club Ln', 11, 8)]
    for c, a, na, nb, wa, wb in X:
        a = np.array(a, float) / np.hypot(*a); b = np.array([a[1], -a[0]]); c = np.array(c, float)
        for s, t_ in ((1, 1), (-1, -1)):                       # far right corner for each direction of travel
            p = outside(c + a * t_ * wb + b * s * wa, b * s, 1.6)
            if KEEPOUT.buffer(1.).contains(Point(*p)) or nb == 'Westchester Dr' or np.hypot(p[0] - 101.9, p[1] + 143.8) < 6: print('  signal left out, no room beside the circuit', nb, np.round(p, 1)); continue
            d, side, w, _ = track(*p); reach = min(11., max(6.5, d[0] - w[0] + 4.5)); signal(p, -b * s, (nb,), reach, green=None if d[0] - w[0] < 40 and SM not in (na, nb) else True); n += 1
    boulevard_arms(); print('  signals', n)
def party():
    """Coloured event light on the ground: magenta around turns 5 to 9, red behind the pit building, as in the helicopter shots."""
    S = np.arange(len(TX)) * TR.get('step', 2.); g = np.random.default_rng(8)
    for s in np.arange(1480, 2330, 17.):
        i = int(np.argmin(np.abs(S - s)))
        for sg, W_ in ((1, WL), (-1, WR)):
            o = W_[i] + g.uniform(14, 62); p = np.array([TX[i], TY[i]]) + sg * TL[i] * o; d, _, w, _ = track(*p)
            if d[0] > w[0] + 9: lamp(*p, gz(*p) + g.uniform(5, 9), (1., .04, .62) if g.random() < .8 else (.45, .05, 1.), g.uniform(16, 46), 3)
    for x, y in ((118, 40), (140, 78), (165, 112), (192, 148), (222, 178), (100, 5), (150, 40)): lamp(x, y, gz(x, y) + 7, (1., .06, .10), 34, 4)
EXTRA = [party, footbridges, monorail, signals]
